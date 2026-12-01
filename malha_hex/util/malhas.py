"""
malhas.py -- geradores de refino e o desfazer ate o ponto fixo. Tudo opera por uma Sessao
(sessao.py), de modo que cada operacao passa pelo contador de splits e cada simplify e consultado no oraculo.

refina_uniforme(S, passadas)        passada global: toda face avaliavel de escala equivalente < l e refinada
                                    uma vez (lista tirada no inicio da passada); l = 1..passadas.
                                    Devolve [(l, anchors_refinadas_na_ordem)].
refina_foco(S, kappa, balancear)    refino em profundidade tipo LOD: uma face avaliavel (escala equivalente e)
                                    e refinada se e < R e dist(centro, foco) * 2**e < kappa, ate nenhuma
                                    mais satisfazer (cada rodada e uma passada global sobre a lista
                                    do inicio); com balancear, uma passada de balanceamento por rodada.
refina_parcial(S, passadas, frac, rnd, balancear)
                                    refino parcial: por passada, uma fracao `frac` dos alvos refinaveis,
                                    sorteados; opcionalmente balanceamento apos cada passada (as
                                    violacoes que ele corrige produzem hexagonos nascidos de join).
desfaz_ate_ponto_fixo(S, ordem, rnd) simplify_rborder em varreduras ate uma varredura completa sem aceite;
                                    ordem: 'aleatoria' | 'escala_decrescente' | 'insercao'.
"""
import math

from malha_hex.util import balanco
from malha_hex import leitura


def escala_eq(mesh, c):
    """escala equivalente de uma face AVALIAVEL (hexagono s; semi de borda s+1), None para semi de interior"""
    t, s = leitura.par(mesh, c)
    if t == 6:
        return s
    return s + 1 if balanco.mate_de(mesh, c) not in mesh.F else None


def _alvos_refinaveis(mesh):
    return [c for c in leitura.alvos(mesh) if balanco.pode_refinar(mesh, c)]


def refina_uniforme(S, passadas, apos_passada=None):
    m = S.mesh
    reg = []
    for lim in range(1, passadas + 1):
        lista = [c for c in _alvos_refinaveis(m) if escala_eq(m, c) is not None and escala_eq(m, c) < lim]
        feitos = []
        for c in lista:
            if c in m.F and leitura.tipo_alvo(m, c) and balanco.pode_refinar(m, c) \
                    and escala_eq(m, c) is not None and escala_eq(m, c) < lim:
                if S.refina(c):
                    feitos.append(c)
        reg.append((lim, feitos))
        if apos_passada is not None:
            apos_passada(lim, feitos)
    return reg


def _foco_padrao(mesh):
    zs = [leitura._z(mesh, c) for c in mesh.F]
    xs = [z.real for z in zs]
    ys = [z.imag for z in zs]
    return complex(sum(xs) / len(xs), sum(ys) / len(ys))


def foco_borda(mesh):
    """foco sobre a borda do dominio: a ancora de menor parte real (hexagono da borda esquerda da base)"""
    return min((leitura._z(mesh, c) for c in mesh.F), key=lambda c: (c.real, c.imag))


def _dist(mesh, c, z0):
    d = leitura._z(mesh, c) - z0
    x, y = 1.5 * mesh.Lx * d.real, 0.8660254037844386 * mesh.Ly * (d.real + 2 * d.imag)
    return math.hypot(x, y)


def refina_foco(S, kappa=1.5, balancear=True, foco=None, max_rodadas=64):
    m = S.mesh
    z0 = foco if foco is not None else _foco_padrao(m)
    rodadas = 0
    for _ in range(max_rodadas):
        lista = []
        for c in _alvos_refinaveis(m):
            e = escala_eq(m, c)
            if e is not None and _dist(m, c, z0) * (2 ** e) < kappa:
                lista.append(c)
        feitos = 0
        for c in lista:
            if c in m.F and leitura.tipo_alvo(m, c) and balanco.pode_refinar(m, c):
                e = escala_eq(m, c)
                if e is not None and _dist(m, c, z0) * (2 ** e) < kappa:
                    feitos += S.refina(c)
        if balancear:
            for _ in range(4):
                f, _p = balanco.passada(m)
                if f == 0:
                    break
        rodadas += 1
        if feitos == 0:
            break
    return rodadas


def refina_parcial(S, passadas, frac, rnd, balancear=True):
    m = S.mesh
    for _ in range(passadas):
        lista = _alvos_refinaveis(m)
        rnd.shuffle(lista)
        for c in lista[: max(1, int(len(lista) * frac))]:
            if c in m.F and leitura.tipo_alvo(m, c) and balanco.pode_refinar(m, c):
                S.refina(c)
        if balancear:
            for _ in range(4):
                f, _p = balanco.passada(m)
                if f == 0:
                    break


def desfaz_ate_ponto_fixo(S, ordem, rnd, max_varreduras=10000, base=None):
    m = S.mesh
    aceitos = varreduras = 0
    while varreduras < max_varreduras:
        lista = leitura.alvos(m)
        if ordem == "aleatoria":
            rnd.shuffle(lista)
        elif ordem == "escala_decrescente":
            lista.sort(key=lambda c: -leitura.par(m, c)[1])
        elif ordem != "insercao":
            raise ValueError(ordem)
        n = 0
        for c in lista:
            if c in m.F and leitura.tipo_alvo(m, c) is not None:
                if S.tenta_simplify(c):
                    n += 1
        aceitos += n
        varreduras += 1
        if n == 0:
            break
    r = {"aceitos": aceitos, "varreduras": varreduras, "faces_finais": len(m.F)}
    if base is not None:
        r["retorna_base"] = leitura.snapshot(m) == base
    return r
