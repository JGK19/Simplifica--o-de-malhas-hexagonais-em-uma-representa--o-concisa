"""
identidade_contador.py -- confere, em malhas reais, que o contador de splits de Sussner (2005), mantido pelo modelo
`ContadorS05`, e recuperavel da propria ancora: para todo hexagono c de escala s,

    n(c) = s - q(c),    q(c) = menor q >= 0 tal que as coordenadas de rede de c sao multiplos de 2^-q.

Se a identidade vale, `simplify` aceita um hexagono (n > 0) exatamente quando `on_lattice(c, s-1)` e verdadeiro, e nenhum
contador precisa ser guardado. A conferencia e experimental (nao e prova): sorteia refinos e simplifies e compara em
todos os hexagonos a cada `--cada` operacoes.

Uso:  python -m malha_hex.corretude.identidade_contador [--sementes 6] [--passos 8000] [--cada 40] [--R 12] [--N 3]
"""
import argparse
import random

from malha_hex.nuvem import HexMeshByte
from malha_hex.corretude.contador_sussner import ContadorS05


def q_min(m, c, qmax=40):
    for q in range(qmax):
        if m.on_lattice(c, q):
            return q
    raise ValueError("ancora fora da rede ate qmax")


def roda(sementes=6, passos=8000, cada=40, R=12, N=3):
    hexagonos = diverg = aceitos = recusados = 0
    for seed in range(sementes):
        random.seed(seed)
        m = HexMeshByte(R, N, 1.0)
        m.basemesh()
        C = ContadorS05(m)
        for passo in range(passos):
            ks = list(m.F.keys())
            hs = [k for k in ks if m.get_t(k) == 6 and m.get_s(k) >= 1]
            c = random.choice(hs) if hs and random.random() < 0.5 else random.choice(ks)
            if random.random() < 0.5:
                if m.get_s(c) < R - 2:
                    m.refine_rborder(c)
            else:
                if m.simplify_rborder(c):
                    aceitos += 1
                else:
                    recusados += 1
            if passo % cada == 0:
                for h in m.F:
                    if m.get_t(h) == 6:
                        hexagonos += 1
                        if C.n.get(h, 0) != m.get_s(h) - q_min(m, h):
                            diverg += 1
    return dict(hexagonos=hexagonos, divergencias=diverg, simplify_aceitos=aceitos, simplify_recusados=recusados)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--sementes", type=int, default=6)
    p.add_argument("--passos", type=int, default=8000)
    p.add_argument("--cada", type=int, default=40)
    p.add_argument("--R", type=int, default=12)
    p.add_argument("--N", type=int, default=3)
    a = p.parse_args()
    print(roda(a.sementes, a.passos, a.cada, a.R, a.N))
