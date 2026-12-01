"""
e1_ciclo.py -- E1: ciclo completo SUBIDA (splits) + DESCIDA (simplifys LIFO pelo log).

Subida: Crescedor(registra=True, cronometra=True, lote=k) -- o MESMO crescimento do E2 (preset parcial/P3, com
balanceamento). O log registra tambem os splits forcados pelo balanceamento (flag 1), de modo que a descida LIFO desfaz
exatamente o historico. Os splits cronometrados da subida sao so os planejados. O log e um array('d')
(re, im) escrito FORA da regiao cronometrada. Descida: de tras para a frente, em lotes de k alvos (homogeneos: planejados em lotes_ns, forcados em lotes_ns_forcadas); os alvos
do lote sao materializados (lista de complex) ANTES do cronometro; a regiao cronometrada so tem o laco
`for c in lote: simplify_rborder(c)` (custo do relogio subtraido, GC desligado se cfg.gc_modo=='off').
Ao fim confere: len(F) e assinatura iguais a malha base, todo simplify aceito.

Modos:
  tempo   : serie de splits (da subida) e de simplifys (da descida) por estagio, em lotes. Controles:
            cfg.log_dobrado (log com o dobro do tamanho, entradas inertes, mantido na memoria),
            cfg.gc_modo on/off (rodar duas vezes). A comparacao com o E2 (mesmo N, sem log) e feita em
            teste_tolerancia compara-log.
  memoria : sem cronometrar; tracemalloc ligado se cfg.rastreia_memoria (padrao; senao os campos tracemalloc_* ficam None e valem bytes_malha exato, getsizeof e RSS); em cada fim de estagio, na subida e na descida:
            tracemalloc atual/pico, getsizeof(F), RSS, tamanho do log, B/face (sem o log); histerese
            (mesmo N na subida e na descida); ponto final com e sem dict(F) (copia).
Saida: cfg.saida/ciclo/e1_<classe>_<tag>_x<exec>_<modo>.json
"""
import gc
import os
import random
import sys
import time
from array import array

from malha_hex.experimentos.comum import configuracao as C
from malha_hex.experimentos.comum import crescimento as G
from malha_hex.experimentos.comum import medida
from malha_hex import leitura
from malha_hex.experimentos.comum import memoria

PACOTE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # pasta do pacote (nuvem/, experimentos/, ...)

ARQS = ["nuvem/__init__.py", "nuvem/pontilhada.py", "nuvem/slots.py", "nuvem/byte.py", "nuvem/chave_inteira.py", "nuvem/chave_float.py", "nuvem/ordenada.py",
        "experimentos/comum/crescimento.py", "experimentos/comum/configuracao.py", "experimentos/comum/memoria.py", "experimentos/e1_ciclo.py"]


def _desce_lote(m, lote, gc_modo, custo):
    pc = time.perf_counter_ns
    simp = m.simplify_rborder
    gc.collect()
    reab = gc.isenabled()
    if gc_modo == "off":
        gc.disable()
    rec = 0
    try:
        t0 = pc()
        for c in lote:
            if simp(c) is False:
                rec += 1
        t1 = pc()
    finally:
        if gc_modo == "off" and reab:
            gc.enable()
    return (t1 - t0 - custo), rec


def _ckpt_memoria(m, log, fase, estagio, base_bytes_log=0):
    import sys as _s
    rss = memoria.rss_bytes()          # ANTES de ler o tracemalloc (a leitura nao entra na contagem)
    bm = memoria.bytes_malha(m.F)      # exato; antes do tracemalloc para que nada transitorio seja contado
    tr = memoria.rastreando()
    cur, pico = (memoria.rastreia_atual(), memoria.rastreia_pico()) if tr else (None, None)
    if tr:
        memoria.rastreia_reseta_pico()
    n = len(m.F)
    lb = memoria.tamanho_log(log) if log is not None else 0
    return dict(fase=fase, estagio=estagio, N=n, tracemalloc_atual=cur, tracemalloc_pico=pico,
                getsizeof_F=_s.getsizeof(m.F), bytes_malha=bm, rss=rss,
                bytes_log=lb, bytes_por_face_sem_log=(cur - lb) / n if (n and tr) else None,
                bytes_malha_por_face=bm / n if n else None)


def _ckpt_fino(m, log, fase, estagio):
    """Checkpoint LEVE (O(1)): N, getsizeof(F), tracemalloc, RSS, log. A memoria da malha desses pontos e
    getsizeof(F) + N * (bytes por face-objeto), formula validada contra bytes_malha exato nos fins de nivel."""
    import sys as _s
    rss = memoria.rss_bytes()
    tr = memoria.rastreando()
    cur, pico = (memoria.rastreia_atual(), memoria.rastreia_pico()) if tr else (None, None)
    return dict(fase=fase, estagio=estagio, fino=True, N=len(m.F), tracemalloc_atual=cur, tracemalloc_pico=pico,
                getsizeof_F=_s.getsizeof(m.F), rss=rss, bytes_log=memoria.tamanho_log(log) if log is not None else 0)


def roda(cfg):
    cfg.valida()
    if cfg.modo == "estrutural":
        raise ValueError("E1 tem modos 'tempo' e 'memoria'")
    if cfg.regime != "U":
        raise ValueError("E1 exige regime U (o log deve reconstruir o historico; o balanceamento tambem e registrado)")
    t_ini = time.time()
    mem = cfg.modo == "memoria"
    G.aquece(cfg)                      # execucao descartada (antes de qualquer cronometro e do tracemalloc)
    rng = random.Random(cfg.semente + 7919 * cfg.exec_id)
    if mem:
        memoria.rss_bytes()            # aquece (ctypes no Windows) antes de ligar o tracemalloc
        if cfg.rastreia_memoria:
            memoria.rastreia_inicia()
    m = G.cria_malha(cfg)
    base_len = len(m.F)
    base_sig = leitura.assinatura(m)
    g = G.Crescedor(m, cfg, rng=rng, registra=True, cronometra=not mem, lote=cfg.k)
    custo = medida._custo_relogio()
    if mem:
        ck = [_ckpt_memoria(m, None, "base", -1)]
    if mem and cfg.ckpt_ops > 0:
        g.gancho_cada = cfg.ckpt_ops
        g.gancho = lambda gg: ck.append(_ckpt_fino(m, g.log, "subida", g.estagio_i))
    sub, limites = [], []
    parcial, motivo, ant = False, None, None
    for i in range(cfg.estagios_total):
        info = g.estagio()
        info["rss"] = memoria.rss_bytes()
        limites.append(len(g.flags))          # em OPERACOES (flags tem uma entrada por operacao)
        sub.append(info)
        if mem:
            ck.append(_ckpt_memoria(m, g.log, "subida", i))
        if g.esgotado:
            parcial, motivo = True, "malha_esgotada"; break
        if G.guarda_ram(ant, info, cfg.limite_ram_gb * 1e9, info["rss"]):
            parcial, motivo = True, "limite_ram"; break
        ant = info
    dobro = None
    if cfg.log_dobrado and not mem:
        dobro = array(g.log.typecode, g.log) + array(g.log.typecode, [0]) * len(g.log) if g.log.typecode == "q" \
            else array("d", g.log) + array("d", [0.0]) * len(g.log)   # entradas inertes, mantido na memoria
    desc = []
    recusados = 0
    nops_desc = 0
    for i in range(len(sub) - 1, -1, -1):
        ini = limites[i - 1] if i > 0 else 0
        fim = limites[i]
        if g._cint:     # chave int: uma entrada por face
            alvos = [g.log[j] for j in range(ini, fim)]
        else:           # complex: (re, im)
            alvos = [complex(g.log[2 * j], g.log[2 * j + 1]) for j in range(ini, fim)]   # fora do cronometro
        marcas = list(g.flags[ini:fim])
        alvos.reverse(); marcas.reverse()
        lotes, lotes_f = [], []
        if not mem:
            a = 0
            while a < len(alvos):                 # lotes homogeneos: nunca misturam splits planejados e forcados
                b = a
                while b < len(alvos) and b - a < cfg.k and marcas[b] == marcas[a]:
                    b += 1
                ns, rec = _desce_lote(m, alvos[a:b], cfg.gc_modo, custo)
                recusados += rec
                (lotes_f if marcas[a] else lotes).append((b - a, ns))
                a = b
        else:
            for c in alvos:
                if m.simplify_rborder(c) is False:
                    recusados += 1
                if cfg.ckpt_ops > 0:
                    nops_desc += 1
                    if nops_desc % cfg.ckpt_ops == 0:
                        ck.append(_ckpt_fino(m, g.log, "descida", i))
        desc.append(dict(estagio=i, N_apos=len(m.F), n_ops=len(alvos), n_ops_forcadas=sum(marcas), lotes_ns=lotes,
                         lotes_ns_forcadas=lotes_f, N_antes=sub[i]["N"]))
        if mem:
            ck.append(_ckpt_memoria(m, g.log, "descida", i))
    ok_final = (len(m.F) == base_len) and (leitura.assinatura(m) == base_sig) and recusados == 0
    extra = {}
    if mem:
        import sys as _s
        if memoria.rastreando():
            c0 = memoria.rastreia_atual()
            copia = dict(m.F)
            extra["copia_dict_F_bytes"] = memoria.rastreia_atual() - c0
            del copia
        else:
            extra["copia_dict_F_bytes"] = None
        memoria.rastreia_para()
    saida_sub = [{k: v for k, v in s.items()} for s in sub]
    obj = dict(meta=dict(config=C.para_dict(cfg), parcial=parcial, motivo_parada=motivo, ok_final=ok_final,
                         recusados=recusados, t_total_s=time.time() - t_ini, bytes_log_final=memoria.tamanho_log(g.log)),
               subida=saida_sub, descida=desc, **({"checkpoints": ck, **extra} if mem else {}))
    caminho = os.path.join(cfg.saida, "ciclo", f"e1_{cfg.classe}_{cfg.tag or 'x'}_x{cfg.exec_id}_{cfg.modo}"
                                      f"{'_logdobrado' if cfg.log_dobrado else ''}.json")
    medida.grava_json(caminho, obj, [os.path.join(PACOTE_DIR, a) for a in ARQS])
    obj["caminho"] = caminho
    return obj


if __name__ == "__main__":
    c = C.da_linha_de_comando(sys.argv[1:], "E1: ciclo completo subida+descida")
    r = roda(c)
    print(r["caminho"], "ok_final:", r["meta"]["ok_final"], "parcial:", r["meta"]["parcial"])
