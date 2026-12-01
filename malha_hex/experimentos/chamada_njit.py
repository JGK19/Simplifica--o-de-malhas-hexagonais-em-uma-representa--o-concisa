"""chamada_njit.py -- criterio custo da fronteira Python->njit. Mede com o NUCLEO ENXUTO (numba_nucleo.py) e a classe HexMeshNumba: por operacao (closure da instancia, como nos testes)
x laco dentro do njit x IntKey Python. Regra de decisao: por operacao / no njit < ~2,5x => seguir com o modo por operacao.
A tabela e pre-dimensionada para o lote (sem rehash no tempo) nos dois modos; o crescimento natural entra nas medidas reais."""
import gc
import json
import os
import random
import statistics
import sys
import time

import numpy as np
from numba import njit

from malha_hex.experimentos.comum import configuracao as C
from malha_hex.experimentos.comum import medida
from malha_hex.nuvem import numba_malha as HN
from malha_hex import leitura
from malha_hex.nuvem import numba_nucleo as nb

PACOTE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # pasta do pacote (nuvem/, experimentos/, ...)

@njit(cache=True)
def lote_split(tab, par, OFF, al):
    for i in range(al.shape[0]):
        nb.refine_rborder(tab, par, OFF, al[i])

@njit(cache=True)
def lote_simp(tab, par, OFF, al):
    rec = 0
    for i in range(al.shape[0] - 1, -1, -1):
        if not nb.simplify_rborder(tab, par, OFF, al[i]):
            rec += 1
    return rec

def constroi(R, alvo, seed):
    rng = random.Random(seed)
    m = leitura.cria("intkey", R, 2, 1.0, vista=False)
    while len(m.F) < alvo:
        hs = [c for c, v in m.F.items() if (v & 7) == 6 and (v >> 3) < R]
        for c in rng.sample(hs, min(len(hs), max(1, (alvo - len(m.F)) // 7))):
            if c in m.F and (m.F[c] & 7) == 6 and (m.F[c] >> 3) < R:
                m.refine_rborder(c)
    return m

TAMANHOS = (20000, 100000)


def main(argv=None):
    cfg = C.da_linha_de_comando(argv if argv is not None else sys.argv[1:], "fronteira Python->njit da classe numba")
    R, k, reps = 8, 4000, 9
    pc = time.perf_counter_ns
    out = []
    for alvo in TAMANHOS:
        print("construindo", alvo, flush=True)
        ref = constroi(R, alvo, 1)
        N = len(ref.F)
        nm = HN.HexMeshNumba(R, 2, 1.0)
        for c, v in ref.F.items():
            nm.F[c] = v
        while nm.F.par[nb.P_N] + 6 * k + 2 * nb.MARGEM > nm.F.par[nb.P_LIM]:
            nm.F.cresce()
        rng = random.Random(5)
        al = rng.sample([c for c, v in ref.F.items() if (v & 7) == 6 and (v >> 3) < R], k)
        alnp = np.array(al, np.int64)
        f = nm.F
        lote_split(f.tab, f.par, nm.OFFa, alnp[:30]); lote_simp(f.tab, f.par, nm.OFFa, alnp[:30])   # aquecimento (e volta ao estado)
        for c in al[:30]: nm.refine_rborder(c)
        for c in al[:30][::-1]: nm.simplify_rborder(c)
        gc.disable()
        res = {"N_faces": N, "k": k}
        for nome, Z in (("A_por_operacao_classe", nm), ("P_IntKey_python", ref)):
            s_, u_ = [], []
            for _ in range(reps):
                rf, sf = Z.refine_rborder, Z.simplify_rborder
                t0 = pc()
                for c in al: rf(c)
                t1 = pc()
                rec = 0
                t2 = pc()
                for c in al[::-1]:
                    if sf(c) is False: rec += 1
                t3 = pc()
                assert rec == 0
                s_.append((t1 - t0) / k); u_.append((t3 - t2) / k)
            res[nome] = {"split_ns": statistics.median(s_), "simplify_ns": statistics.median(u_), "split_min_max": [min(s_), max(s_)], "simplify_min_max": [min(u_), max(u_)]}
        s_, u_ = [], []
        for _ in range(reps):
            t0 = pc(); lote_split(f.tab, f.par, nm.OFFa, alnp); t1 = pc()
            t2 = pc(); rec = lote_simp(f.tab, f.par, nm.OFFa, alnp); t3 = pc()
            assert rec == 0
            s_.append((t1 - t0) / k); u_.append((t3 - t2) / k)
        res["B_laco_no_njit"] = {"split_ns": statistics.median(s_), "simplify_ns": statistics.median(u_), "split_min_max": [min(s_), max(s_)], "simplify_min_max": [min(u_), max(u_)]}
        gc.enable()
        assert len(nm.F) == N and dict(nm.F.items()) == dict(ref.F.items())
        A, B, P = res["A_por_operacao_classe"], res["B_laco_no_njit"], res["P_IntKey_python"]
        res["A_sobre_B"] = {"split": A["split_ns"] / B["split_ns"], "simplify": A["simplify_ns"] / B["simplify_ns"]}
        res["P_sobre_A"] = {"split": P["split_ns"] / A["split_ns"], "simplify": P["simplify_ns"] / A["simplify_ns"]}
        res["P_sobre_B"] = {"split": P["split_ns"] / B["split_ns"], "simplify": P["simplify_ns"] / B["simplify_ns"]}
        out.append(res)
        print(json.dumps(res, indent=1), flush=True)
    caminho = os.path.join(cfg.saida, "chaves", f"chamada_njit_{cfg.tag or 'x'}.json")
    medida.grava_json(caminho, dict(config=C.para_dict(cfg), tamanhos=out, regra="A_sobre_B < ~2,5 => segue o modo por operacao"),
                       [os.path.join(PACOTE_DIR, a) for a in ("nuvem/numba_nucleo.py", "nuvem/numba_malha.py", "experimentos/chamada_njit.py")])
    print(caminho)
    return caminho


if __name__ == "__main__":
    main()
