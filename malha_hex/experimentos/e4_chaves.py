"""
e4_chaves.py -- E4: o acesso ao dicionario depende do TIPO da chave? (diagnostico)

Entrada: as chaves reais (ancoras) de uma malha Byte crescida por estagios (mesmo crescimento do E2, sem medir
as operacoes das classes). Em cada estagio, com o MESMO conjunto de pontos de rede, constroi tres dicionarios
que diferem so na chave: 'complex' (a ancora, como nas classes), 'tupla' ((i,j) inteiros) e 'int' (i*M + j),
onde i = re*2^e, j = im*2^e (e = menor expoente que torna a conversao exata). Mede ns por acesso a chave
existente (acerto) e a chave ausente (falha), em ordem aleatoria, GC desligado, relogio calibrado.
Alem desses tres, mede (grupos "intkey" e "floatkey") as chaves REAIS das classes IntKey e FloatKey (ref.chave(ancora)), que
diferem da chave "int" acima (i*M + j); o Sorted usa a mesma chave da IntKey (sem hash) e a Numba a da IntKey (secao "numba").
Registra tambem quantos valores de hash distintos ha entre as chaves e quantas posicoes distintas (hash & mascara)
a tabela alcanca: se hashes distintos << chaves, o custo de acesso cresce com N por colisao, nao por cache.
Saida: cfg.saida/chaves/e4_chaves_<tag>.json  e uma tabela impressa.
"""
import gc
import os
import random
import sys
import time

import numpy as np
from numba import njit

from malha_hex.experimentos.comum import configuracao as C
from malha_hex.experimentos.comum import crescimento as G
from malha_hex.experimentos.comum import medida
from malha_hex import leitura
from malha_hex.nuvem import numba_nucleo as nb

PACOTE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # pasta do pacote (nuvem/, experimentos/, ...)


@njit(cache=True)
def _soma_buscas(tab, q):
    s = 0
    for i in range(q.shape[0]):
        s += nb.tget(tab, q[i])
    return s


@njit(cache=True)
def _sondas(tab, q):
    """posicoes visitadas por busca (inclui a que acha ou a vazia que termina): soma e maximo"""
    mask = np.uint64(tab.shape[0] - 1)
    tot = 0
    mx = 0
    for n in range(q.shape[0]):
        key = q[n]
        i = nb._hh(key, mask)
        c = 1
        while True:
            s = tab[i]
            if s == nb.EMPTY or (s >> 8) == key:
                break
            i = (i + 1) & np.int64(mask)
            c += 1
        tot += c
        if c > mx:
            mx = c
    return tot, mx


def mede_numba(ref, chaves, idx, custo):
    """A tabela da classe numba (nbcore) sobre as MESMAS ancoras, com a chave da IntKey: carga como no crescimento da classe
    (menor potencia de 2 com n <= 2/3), custo por busca DENTRO do njit (sem a fronteira com o Python) e comprimento das sondagens
    (qualidade do hash fmix64 nesses pontos; sem colisao ideal de enderecamento aberto com sondagem linear: hits ~ (1+1/(1-a))/2)."""
    ks = np.array([ref.chave(c) for c in chaves], dtype=np.int64)
    cap = 1024
    while len(ks) > (2 * cap) // 3:
        cap *= 2
    tab = np.full(cap, nb.EMPTY, dtype=np.int64)
    for k in ks.tolist():
        nb.tput(tab, k, 1)
    ac = ks[np.array(idx)]
    au = ac + 1
    au = np.where(np.isin(au, ks), -au - 1, au)
    _soma_buscas(tab, ac[:8]); _sondas(tab, ac[:8])           # aquecimento
    gc.collect()
    gc.disable()
    try:
        t0 = time.perf_counter_ns(); _soma_buscas(tab, ac); t1 = time.perf_counter_ns()
        t2 = time.perf_counter_ns(); _soma_buscas(tab, au); t3 = time.perf_counter_ns()
    finally:
        gc.enable()
    sa, ma = _sondas(tab, ac)
    sf, mf = _sondas(tab, au)
    alfa = len(ks) / cap
    msk = np.uint64(cap - 1)                              # posicao inicial = fmix64(chave) & mascara, a MESMA definicao usada nos dicts
    pos = len({int(nb._hh(int(k), msk)) for k in ks.tolist()})
    return dict(posicoes_distintas=pos, posicoes_tabela=cap, ns_acerto=(t1 - t0 - custo) / len(ac), ns_falha=(t3 - t2 - custo) / len(au),
                carga=alfa, capacidade=cap, bits_chave=int(max(abs(int(ks.max())), abs(int(ks.min()))).bit_length()),
                sondas_media_acerto=sa / len(ac), sondas_media_falha=sf / len(au), sondas_max=int(max(ma, mf)),
                sondas_ideal_acerto=0.5 * (1 + 1 / (1 - alfa)), sondas_ideal_falha=0.5 * (1 + 1 / (1 - alfa) ** 2))


def expoente_exato(chaves, emax=40):
    for e in range(0, emax):
        f = 2.0 ** e
        if all(k.real * f == int(k.real * f) and k.imag * f == int(k.imag * f) for k in chaves):
            return e
    raise ValueError("chaves nao sao diadicas ate 2^-%d" % emax)


def ns_por_acesso(d, ks, custo):
    gc.collect()
    gc.disable()
    try:
        t0 = time.perf_counter_ns()
        for k in ks:
            d[k]
        t1 = time.perf_counter_ns()
    finally:
        gc.enable()
    return (t1 - t0 - custo) / len(ks)


def ns_por_falha(d, ks, custo):
    gc.collect()
    gc.disable()
    try:
        t0 = time.perf_counter_ns()
        for k in ks:
            k in d
        t1 = time.perf_counter_ns()
    finally:
        gc.enable()
    return (t1 - t0 - custo) / len(ks)


def mede_chaves(chaves, k, rng, custo, ref=None, ref_float=None):
    e = expoente_exato(chaves)
    f = 2.0 ** e
    I = [int(c.real * f) for c in chaves]
    J = [int(c.imag * f) for c in chaves]
    mi, mj = min(I), min(J)
    M = 1 << 32
    tipos = {
        "complex": (chaves, lambda c: complex(c.real + 0.0, c.imag + 0.0)),
    }
    cs = chaves
    ts = [(i, j) for i, j in zip(I, J)]
    ints = [(i - mi) * M + (j - mj) for i, j in zip(I, J)]
    grupos = {"complex": cs, "tupla": ts, "int": ints}
    if ref is not None:                                   # chave real da classe IntKey (e da Sorted e da Numba)
        grupos["intkey"] = [ref.chave(c) for c in chaves]
    if ref_float is not None:                             # chave real da classe FloatKey: float(chave int)
        grupos["floatkey"] = [ref_float.chave(c) for c in chaves]
    n = len(chaves)
    idx = [rng.randrange(n) for _ in range(min(k, 4 * n))]
    out = {"N": n, "expoente": e}
    for nome, ks in grupos.items():
        d = dict.fromkeys(ks, 1)
        hs = {hash(x) for x in ks}
        mascara = (1 << max(3, (len(d) * 3 // 2).bit_length())) - 1
        acertos = [ks[i] for i in idx]
        if nome == "complex":
            ausentes = [x + complex(2.0 ** -(e + 3), 0) for x in acertos]
        elif nome == "tupla":
            ausentes = [(x[0] + 0.5, x[1]) for x in acertos]
        else:                                             # int, intkey, floatkey: vizinha numerica ausente
            ausentes = [x + 1 for x in acertos]
            ausentes = [a if a not in d else -a - 1 for a in ausentes]
        out[nome] = dict(
            ns_acerto=ns_por_acesso(d, acertos, custo),
            ns_falha=ns_por_falha(d, ausentes, custo),
            hashes_distintos=len(hs),
            posicoes_distintas=len({h & mascara for h in hs}),
            posicoes_tabela=mascara + 1)
    if ref is not None:
        out["numba"] = mede_numba(ref, chaves, idx, custo)
    return out


def roda(cfg, k=20000):
    cfg.valida()
    rng = random.Random(cfg.semente)
    cfg.classe = "byte"
    m = G.cria_malha(cfg)
    g = G.Crescedor(m, cfg, rng=random.Random(cfg.semente + 1))
    custo = medida._custo_relogio()
    ref = leitura.cria("intkey", cfg.R, cfg.N_base, cfg.L, vista=False)      # so converte ancora -> chave inteira
    ref_f = leitura.cria("floatkey", cfg.R, cfg.N_base, cfg.L, vista=False)  # ancora -> chave float (limite 53 bits)
    est = []
    for i in range(cfg.estagios_total):
        info = g.estagio()
        r = mede_chaves(list(m.F), k, rng, custo, ref, ref_f)
        r["estagio"] = i
        est.append(r)
        print(f"  estagio {i}: N={r['N']:,}  acerto ns: complex {r['complex']['ns_acerto']:.0f} | tupla "
              f"{r['tupla']['ns_acerto']:.0f} | int {r['int']['ns_acerto']:.0f} | intkey {r['intkey']['ns_acerto']:.0f} "
              f"(pos {r['intkey']['posicoes_distintas']}) | floatkey {r['floatkey']['ns_acerto']:.0f}   hashes distintos/N (complex): "
              f"{r['complex']['hashes_distintos']/r['N']:.3f}   numba: acerto {r['numba']['ns_acerto']:.0f} ns, sondas "
              f"{r['numba']['sondas_media_acerto']:.2f} (ideal {r['numba']['sondas_ideal_acerto']:.2f})", flush=True)
        if g.esgotado:
            break
    caminho = os.path.join(cfg.saida, "chaves", f"e4_chaves_{cfg.tag or 'x'}.json")
    medida.grava_json(caminho, dict(config=C.para_dict(cfg), estagios=est),
                       [os.path.join(PACOTE_DIR, a)
                        for a in ("nuvem/__init__.py", "nuvem/pontilhada.py", "nuvem/slots.py", "nuvem/byte.py", "nuvem/chave_inteira.py", "nuvem/chave_float.py", "nuvem/ordenada.py",
                         "experimentos/comum/crescimento.py", "experimentos/e4_chaves.py", "nuvem/numba_nucleo.py")])
    return dict(caminho=caminho, estagios=est)


if __name__ == "__main__":
    c = C.da_linha_de_comando(sys.argv[1:], "E4: acesso ao dicionario por tipo de chave")
    r = roda(c)
    print(r["caminho"])
