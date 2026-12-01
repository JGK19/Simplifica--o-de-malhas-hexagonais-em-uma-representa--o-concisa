"""
sondas.py -- medicao por PAR INVERSO.

Um lote = k splits cronometrados (refine_rborder em k faces distintas, em ordem), depois os k simplifys
correspondentes na ORDEM INVERSA (simplify_rborder), cronometrados. Ao fim a malha e identica a de antes.
Fora das regioes cronometradas: coleta de lixo, conferencia de len(F) (todo simplify aceito).
Dentro delas: so chamadas aos metodos das classes (laco for + chamada). O custo do relogio e subtraido.

Funcoes
    escolhe_alvos(mesh, k, estrato, rng, R)   -> (alvos, escalas, k_efetivo)
    lote_par(mesh, alvos, gc_modo, cache_fria_buf=None, tipo="A") -> dict(ns_split, ns_simplify, ok, ... + celulas frio/quente)
    lote_pareado(...)   -> dois lotes (A e B) fundidos; rodada: cada malha recebe um lote A e um B (media = (frio+quente)/2)
    rodada(alvo, controle, rng, k, estrato, ordem, ...)  -> dict(alvo=..., controle=...)   (ABBA/BAAB)
    ablacao(mesh, ...)  context manager: mesh.on_lattice = lambda c, s: True  (atributo de instancia)
    buffer_cache(mb)    -> bytearray para expulsar a cache
"""
import gc
import time
from contextlib import contextmanager

from malha_hex.util import balanco
from malha_hex.experimentos.comum import medida
from malha_hex import leitura
from malha_hex.util.malhas import escala_eq


def _valido(mesh, c, estrato, R):
    if c not in mesh.F:
        return False
    tp = leitura.tipo_alvo(mesh, c)
    if tp is None:
        return False
    t, s = leitura.par(mesh, c)
    if estrato == "hex":
        return tp == "h" and s < R and balanco.pode_refinar(mesh, c)
    return tp == "b" and s < R - 1 and balanco.pode_refinar(mesh, c)


LIMITE_VARREDURA = 5000      # malhas ate esse tamanho: varredura completa (semantica exata)
TENTATIVAS_POR_ALVO = 60     # amostragem por rejeicao: ate 60*k sorteios antes de varrer


def escolhe_alvos(mesh, k, estrato, rng, R=None, cache=None):
    """k faces DISTINTAS do estrato. 'hex': hexagonos refinaveis com s<R; 'borda': semis de borda
    refinaveis com s<R-1. Se ha menos de k, usa todas.
    Custo: malhas pequenas (<= LIMITE_VARREDURA faces) varrem F; malhas grandes sorteiam chaves de F por
    rejeicao (uniforme entre as validas) e, se a taxa de acerto for baixa (estrato raro, como a borda),
    fazem UMA varredura e guardam o conjunto em `cache` (dict valido enquanto a malha nao mudar entre
    estagios; o par inverso restaura a malha, entao vale durante todo o estagio)."""
    R = R if R is not None else getattr(mesh, "R", 10 ** 9)
    n = len(mesh.F)
    if cache is None:
        cache = {}
    pool = cache.get(("pool", estrato))
    if pool is None and n > LIMITE_VARREDURA and estrato == "hex":
        chaves = cache.get("chaves")
        if chaves is None:
            chaves = cache["chaves"] = list(mesh.F)
        achados, vistos, tent = [], set(), 0
        while len(achados) < k and tent < TENTATIVAS_POR_ALVO * k:
            c = chaves[rng.randrange(len(chaves))]
            tent += 1
            if c in vistos:
                continue
            vistos.add(c)
            if _valido(mesh, c, estrato, R):
                achados.append(c)
        if len(achados) >= k:
            esc = [leitura.par(mesh, c)[1] for c in achados]
            return achados, esc, len(achados)
    if pool is None:
        pool = [c for c in leitura.alvos(mesh) if _valido(mesh, c, estrato, R)]
        if n > LIMITE_VARREDURA:
            cache[("pool", estrato)] = pool
    if len(pool) <= k:
        sel = list(pool)
        rng.shuffle(sel)
    else:
        sel = rng.sample(pool, k)
    esc = [leitura.par(mesh, c)[1] for c in sel]
    return sel, esc, len(sel)


def buffer_cache(mb):
    return bytearray(int(mb) * 1024 * 1024)


_EXP = {"buf": None, "mb": 128}          # buffer global de expulsao (criado na 1a chamada de expulsa_cache)
CELULAS = ("ns_split_frio", "ns_split_quente", "ns_simplify_frio", "ns_simplify_quente")


def configura_expulsao(mb):
    """Tamanho (MB) do buffer varrido para expulsar a cache (cfg.buffer_cache_mb); recria o buffer na proxima chamada."""
    _EXP["mb"], _EXP["buf"] = int(mb), None


def _expulsa(buf):
    """Escreve 1 byte por linha de cache (64 B) do buffer: expulsa os dados da malha das caches."""
    try:
        import numpy as np
    except ImportError:
        for i in range(0, len(buf), 64):
            buf[i] = (buf[i] + 1) & 255
        return
    a = np.frombuffer(buf, dtype=np.uint8)
    a[::64] += 1


def expulsa_cache():
    if _EXP["buf"] is None:
        _EXP["buf"] = bytearray(_EXP["mb"] * 1024 * 1024)
    _expulsa(_EXP["buf"])


def lote_par(mesh, alvos, gc_modo="off", cache_fria_buf=None, tipo="A"):
    """Executa o par inverso sobre k alvos. Devolve ns/op de split e de simplify (liquidos do relogio).

    tipo 'A' (protocolo anterior + expulsao): expulsa a cache; k splits (1o toque nos alvos: FRIO); k simplifys na ordem inversa
        (2o toque, logo apos o split: QUENTE; FRIO se cache_fria_buf, que expulsa a cache entre as duas fases).
    tipo 'B': refina os k alvos (fora do cronometro), expulsa a cache; k simplifys na ordem inversa (1o toque: FRIO); k splits
        (2o toque: QUENTE); restaura (simplifys, fora do cronometro).
    Uma rodada/par de lotes usa um lote A e um B (ordem sorteada): a media por malha e (frio + quente) / 2 em cada operacao.
    Saida: as chaves de sempre (ns_split, ns_simplify, ok, k_efetivo, recusados, crescimento_F) e, ADICIONADAS, tipo, ordem_fases,
    os tempos totais (t_split_ns, t_simplify_ns, custo_ns) e as celulas ns_{split,simplify}_{frio,quente} (None onde nao se aplica)."""
    if tipo not in ("A", "B"):
        raise ValueError(f"tipo de lote invalido: {tipo}")
    if tipo == "B" and cache_fria_buf is not None:
        raise ValueError("a variante de cache fria usa o lote tipo A")
    n = len(alvos)
    if n == 0:
        return dict(ns_split=None, ns_simplify=None, ok=True, k_efetivo=0, tipo=tipo, **{c: None for c in CELULAS})
    custo = medida._custo_relogio()
    pc = time.perf_counter_ns
    n0 = len(mesh.F)
    reab = gc.isenabled()
    if reab:
        gc.collect()      # (se o chamador ja desligou o GC para o estagio inteiro, nao coleta de novo)
    if gc_modo == "off":
        gc.disable()
    rev = alvos[::-1]
    refine, simplify = mesh.refine_rborder, mesh.simplify_rborder
    recusados = 0
    try:
        if tipo == "A":
            expulsa_cache()
            t0 = pc()
            for c in alvos:
                refine(c)
            t1 = pc()
            n1 = len(mesh.F)
            if cache_fria_buf is not None:
                _expulsa(cache_fria_buf)
            t2 = pc()
            for c in rev:
                if simplify(c) is False:
                    recusados += 1
            t3 = pc()
            t_split, t_simp = t1 - t0, t3 - t2
            reg_split, reg_simp = "frio", ("frio" if cache_fria_buf is not None else "quente")
            ordem_fases = "split>simplify"
        else:
            for c in alvos:                      # pre-refino: fora do cronometro
                refine(c)
            n1 = len(mesh.F)
            expulsa_cache()                      # sem isto o pre-refino esquentaria o 1o bloco cronometrado
            t0 = pc()
            for c in rev:
                if simplify(c) is False:
                    recusados += 1
            t1 = pc()
            t2 = pc()
            for c in alvos:
                refine(c)
            t3 = pc()
            for c in rev:                        # restaura: fora do cronometro
                if simplify(c) is False:
                    recusados += 1
            t_simp, t_split = t1 - t0, t3 - t2
            reg_split, reg_simp = "quente", "frio"
            ordem_fases = "simplify>split"
    finally:
        if gc_modo == "off" and reab:
            gc.enable()
    ok = (len(mesh.F) == n0) and recusados == 0
    ns_split, ns_simp = (t_split - custo) / n, (t_simp - custo) / n
    r = dict(ns_split=ns_split, ns_simplify=ns_simp, ok=ok, k_efetivo=n, recusados=recusados, crescimento_F=n1 - n0,
             tipo=tipo, ordem_fases=ordem_fases, t_split_ns=t_split, t_simplify_ns=t_simp, custo_ns=custo)
    for c in CELULAS:
        r[c] = None
    r["ns_split_" + reg_split] = ns_split
    r["ns_simplify_" + reg_simp] = ns_simp
    return r


def _media(lst, campo):
    v = [x[campo] for x in lst if x.get(campo) is not None]
    return sum(v) / len(v) if v else None


def agrega(lotes):
    """Medias das chaves de sempre e das quatro celulas sobre uma lista de lotes (dicts de lote_par)."""
    d = dict(ns_split=_media(lotes, "ns_split"), ns_simplify=_media(lotes, "ns_simplify"),
             ok=all(x["ok"] for x in lotes), k_efetivo=lotes[0]["k_efetivo"])
    for c in CELULAS:
        d[c] = _media(lotes, c)
    return d


def tipos_do_par(rng):
    """['A','B'] ou ['B','A'] (sorteado): os dois lotes de uma mesma malha numa rodada."""
    return ["A", "B"] if rng.getrandbits(1) == 0 else ["B", "A"]


def lote_pareado(mesh, alvos_a, alvos_b, gc_modo, rng):
    """Dois lotes (A e B, ordem sorteada, alvos distintos) fundidos num dict com a forma de um lote_par."""
    tp = tipos_do_par(rng)
    r1 = lote_par(mesh, alvos_a, gc_modo, tipo=tp[0])
    r2 = lote_par(mesh, alvos_b, gc_modo, tipo=tp[1])
    d = agrega([r1, r2])
    d.update(recusados=r1.get("recusados", 0) + r2.get("recusados", 0), crescimento_F=r1.get("crescimento_F"),
             tipo="AB", bruto=[r1, r2])
    return d


def rodada(alvo, controle, rng, k, estrato, ordem="ABBA", R=None, gc_modo="off", cache_fria_buf=None,
           k_controle=None, cache_alvo=None, cache_ctl=None):
    """Alterna lotes no alvo (A) e no controle (B). ordem 'ABBA' ou 'BAAB': a deriva da maquina afeta
    os dois. Cada malha recebe DOIS lotes: um tipo A e um tipo B (ordem sorteada, independente entre as malhas), de modo que a
    media por malha seja (frio + quente) / 2. Com cache_fria_buf o alvo usa so o tipo A (variante). Devolve medias por malha e a
    lista bruta."""
    seq = {"ABBA": "ABBA", "BAAB": "BAAB"}[ordem]
    bruto = {"A": [], "B": []}
    tipos = {"A": tipos_do_par(rng), "B": tipos_do_par(rng)}
    for ch in seq:
        m = alvo if ch == "A" else controle
        kk = k if ch == "A" else (k_controle or k)
        alv, _e, ke = escolhe_alvos(m, kk, estrato, rng, R, cache_alvo if ch == "A" else cache_ctl)
        tp = tipos[ch].pop(0)
        if ch == "A" and cache_fria_buf is not None:
            r = lote_par(m, alv, gc_modo, cache_fria_buf, "A")
        else:
            r = lote_par(m, alv, gc_modo, tipo=tp)
        bruto[ch].append(r)
    a, c = agrega(bruto["A"]), agrega(bruto["B"])
    a["repetido"] = False
    return dict(alvo=a, controle=c, ordem=ordem, bruto=bruto)


@contextmanager
def ablacao(mesh):
    """Troca on_lattice por 'sempre verdadeiro' via atributo de instancia (a classe nao muda)."""
    tinha = "on_lattice" in mesh.__dict__
    antigo = mesh.__dict__.get("on_lattice")
    mesh.on_lattice = lambda c, s: True
    try:
        yield mesh
    finally:
        if tinha:
            mesh.on_lattice = antigo
        else:
            delattr(mesh, "on_lattice")       # (via __delattr__: a classe numba desliga a flag da ablacao)
