"""
fuzz.py -- fuzz comum com oraculo. Cada funcao devolve o resumo da Sessao + parametros.

fuzz_comum(nome, N, R, n_ops, seed, cada=1, checker_consulta=False)
    mesma sequencia aleatoria de equivalencia.gera_ops (refine_rborder / simplify_rborder em hexagonos e semis de
    borda); o oraculo e consultado antes de cada simplify; verificador_geometrico completo a cada `cada` operacoes
    e ao final (cada=0: so ao final).
fuzz_balanceado(nome, N, R, passadas, frac, seed, ordem, cada_varredura_checker=True)
    refino PARCIAL com balanceamento (balanco.py) -- produz hexagonos nascidos de join -- seguido de
    desfazer ate o ponto fixo com consulta a cada simplify; verificador_geometrico apos cada varredura e ao final.
fuzz_foco(nome, N, R, seed, kappa, ordem)
    refino em profundidade ate a escala R (tipo LOD, com balanceamento) e desfazer ate o ponto fixo.
"""
import random

from malha_hex.corretude import verificador_geometrico
from malha_hex.corretude import equivalencia
from malha_hex import leitura
from malha_hex.util import malhas
from malha_hex.corretude.sessao import Sessao


def _novo(nome, N, R, checker_consulta=False, classes=None):
    m = leitura.cria(nome, R, N, classes=classes)
    base = leitura.snapshot(m)
    return Sessao(m, checker=checker_consulta), base


def fuzz_comum(nome, N, R, n_ops, seed, cada=1, checker_consulta=False, classes=None):
    S, base = _novo(nome, N, R, checker_consulta, classes)
    ops, info = equivalencia.gera_ops(N, R, n_ops, seed)
    for i, (op, c, _esp) in enumerate(ops, 1):
        if op == "r":
            S.refina(c)
        else:
            S.tenta_simplify(c)
        if cada and i % cada == 0:
            S.verifica_malha()
    S.verifica_malha()
    r = S.resumo()
    r["params"] = dict(tipo="comum", nome=nome, N=N, R=R, n_ops=len(ops), seed=seed, faces_finais=len(S.mesh.F))
    return r


def fuzz_balanceado(nome, N, R, passadas, frac, seed, ordem="aleatoria", checker_por_varredura=True,
                    checker_consulta=False, classes=None, balancear=True):
    S, base = _novo(nome, N, R, checker_consulta, classes)
    rnd = random.Random(seed)
    malhas.refina_parcial(S, passadas, frac, rnd, balancear=balancear)
    S.verifica_malha()
    n_join = sum(1 for c, t, s in leitura.faces(S.mesh) if t == 6 and S.ctr.n.get(c, 0) == 0 and s >= 1)
    faces_pico = len(S.mesh.F)
    r_desfaz = malhas.desfaz_ate_ponto_fixo(S, ordem, rnd, base=base)
    S.verifica_malha()
    r = S.resumo()
    r["params"] = dict(tipo="balanceado" if balancear else "parcial_sem_balanco", nome=nome, N=N, R=R, passadas=passadas, frac=frac, seed=seed,
                       ordem=ordem, faces_pico=faces_pico, hexagonos_join_no_pico=n_join, **r_desfaz)
    return r


def fuzz_foco(nome, N, R, seed, kappa=1.5, ordem="aleatoria", balancear=True, checker_consulta=False, classes=None,
              foco_modo="centro"):
    S, base = _novo(nome, N, R, checker_consulta, classes)
    rnd = random.Random(seed)
    foco = malhas.foco_borda(S.mesh) if foco_modo == "borda" else None
    rod = malhas.refina_foco(S, kappa, balancear, foco=foco)
    S.verifica_malha()
    smax = max(s for _, _, s in leitura.faces(S.mesh))
    n_join = sum(1 for c, t, s in leitura.faces(S.mesh) if t == 6 and S.ctr.n.get(c, 0) == 0 and s >= 1)
    faces_pico = len(S.mesh.F)
    r_desfaz = malhas.desfaz_ate_ponto_fixo(S, ordem, rnd, base=base)
    S.verifica_malha()
    r = S.resumo()
    r["params"] = dict(tipo="foco", nome=nome, N=N, R=R, seed=seed, kappa=kappa, balancear=balancear,
                       ordem=ordem, foco_modo=foco_modo, rodadas=rod, escala_max=smax, faces_pico=faces_pico,
                       hexagonos_join_no_pico=n_join, **r_desfaz)
    return r


def fuzz_uniforme(nome, N, R, passadas, seed, ordem="aleatoria", classes=None, checker_consulta=False):
    """refino por passada global ate `passadas` e desfazer ate o ponto fixo (sem balanceamento: nao e acionado)"""
    S, base = _novo(nome, N, R, checker_consulta, classes)
    rnd = random.Random(seed)
    malhas.refina_uniforme(S, passadas)
    S.verifica_malha()
    faces_pico = len(S.mesh.F)
    r_desfaz = malhas.desfaz_ate_ponto_fixo(S, ordem, rnd, base=base)
    S.verifica_malha()
    r = S.resumo()
    r["params"] = dict(tipo="uniforme", nome=nome, N=N, R=R, passadas=passadas, seed=seed, ordem=ordem,
                       faces_pico=faces_pico, **r_desfaz)
    return r
