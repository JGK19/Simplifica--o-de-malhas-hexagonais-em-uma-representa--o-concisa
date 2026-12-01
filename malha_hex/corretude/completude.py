"""
completude.py -- completude do desfazer: o ponto fixo de simplify_rborder volta a malha base?

experimento(familia, nome, seeds, ordens, classes=None, **kw)
    familia: 'uniforme' | 'parcial' (sem balanceamento) | 'balanceado' | 'foco' | 'foco_sem_balanco'
    Para cada semente e cada ordem de desfazer ('aleatoria', 'escala_decrescente', 'insercao'): constroi a
    malha, desfaz ate o ponto fixo e registra se o resultado e IGUAL a malha base (snapshot).
    Devolve (linhas, soma_resumos). `classes` injeta um registro de mutantes (ex.: on_lattice sempre True).
wilson(k, n, z=1.96)  intervalo de Wilson para a proporcao k/n.
taxa(linhas)          (k, n, (lo, hi)) de `retorna_base`.
"""
import math

from malha_hex.corretude import fuzz
from malha_hex.corretude.sessao import soma_resumos


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    meia = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centro - meia), min(1.0, centro + meia))


def taxa(linhas):
    n = len(linhas)
    k = sum(1 for l in linhas if l["retorna_base"])
    return k, n, wilson(k, n)


def experimento(familia, nome, seeds, ordens=("aleatoria", "escala_decrescente", "insercao"), classes=None, **kw):
    linhas, resumos = [], []
    for seed in seeds:
        for ordem in ordens:
            if familia == "uniforme":
                r = fuzz.fuzz_uniforme(nome, kw.get("N", 2), kw["R"], kw.get("passadas", kw["R"]), seed, ordem, classes)
            elif familia in ("parcial", "balanceado"):
                r = fuzz.fuzz_balanceado(nome, kw.get("N", 2), kw["R"], kw.get("passadas", 6), kw.get("frac", 0.3),
                                         seed, ordem, classes=classes, balancear=(familia == "balanceado"))
            elif familia in ("foco", "foco_sem_balanco"):
                r = fuzz.fuzz_foco(nome, kw.get("N", 2), kw["R"], seed, kw.get("kappa", 1.5), ordem,
                                   balancear=(familia == "foco"), classes=classes)
            else:
                raise ValueError(familia)
            p = r["params"]
            linhas.append({"seed": seed, "ordem": ordem, "retorna_base": p["retorna_base"],
                           "faces_pico": p["faces_pico"], "aceitos": p["aceitos"],
                           "faces_finais": p["faces_finais"], "violacoes_checker": len(r["violacoes_checker"])})
            resumos.append(r)
    return linhas, soma_resumos(resumos)
