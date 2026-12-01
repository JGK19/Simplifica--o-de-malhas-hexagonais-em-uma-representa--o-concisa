"""
exaustivo.py -- auditoria exaustiva em malha pequena.

audita(nome, N, R, max_estados, classes=None)
    Busca em largura a partir da malha base. Um ESTADO e o par (F, historico do contador: n, sc,
    join_antigo): o mesmo F alcancado por historicos diferentes e explorado separadamente, porque a regra de
    rede da classe so olha F e o oraculo (camada P) olha o historico. Transicoes de um estado: para cada
    alvo c (hexagono ou semi de borda): refine_rborder(c) (se can_refine) e simplify_rborder(c) (consultado
    no oraculo antes; se aceito, gera o estado filho). Cada estado novo e conferido pelo verificador_geometrico completo.
    Para quando a fila esvazia (espaco ALCANCAVEL esgotado: `completo=True`) ou ao atingir max_estados.
    Devolve: n_estados, n_consultas, completo, matriz (soma), divergencias, violacoes_checker, etc.
"""
from collections import Counter, deque

from malha_hex.util import balanco
from malha_hex.corretude import verificador_geometrico
from malha_hex import leitura
from malha_hex.corretude.sessao import Sessao


def _chave(S):
    r = S.ctr
    return (frozenset(leitura.snapshot(S.mesh).items()), frozenset(r.n.items()), frozenset(r.join_antigo.items()))


def _clona(S, ref):
    m2 = leitura.copia(S.mesh)
    if not hasattr(S.mesh, "copia_nativa"):
        # classes de chave complexa: F e um dict proprio. Nas classes com vista (IntKey/FloatKey, vista_inteira.py) F e uma
        # vista da malha nativa; trocar F por um dict a descolaria da malha nativa (o refino leria um estado, o
        # snapshot outro), o que gerava divergencias e um espaco de estados que nao fechava.
        m2.F = dict(m2.F)
    S2 = Sessao(m2, ref=ref)
    S2.ctr.n = dict(S.ctr.n)
    S2.ctr.join_antigo = dict(S.ctr.join_antigo)
    return S2


def audita(nome, N, R, max_estados=100000, classes=None):
    base = leitura.cria(nome, R, N, classes=classes)
    ref = verificador_geometrico.referencia(base)
    S0 = Sessao(base, ref=ref)
    vistos = {_chave(S0)}
    fila = deque([S0])
    tot = Counter()
    matriz = Counter()
    causas = Counter()
    exemplos = {}
    n_est = 0
    truncou = False
    while fila:
        S = fila.popleft()
        n_est += 1
        if not verificador_geometrico.verifica(S.mesh, ref).ok:
            tot["violacoes_checker"] += 1
        if not S.ctr.consistente():
            tot["contador_inconsistente"] += 1
        for c in leitura.alvos(S.mesh):
            filhos = []
            if balanco.pode_refinar(S.mesh, c):
                f = _clona(S, ref)
                f.refina(c)
                filhos.append(f)
            f = _clona(S, ref)
            f.tenta_simplify(c)
            filhos.append(f)
            for f in filhos:
                for k, v in f.matriz.items():
                    matriz[k] += v
                for k, v in f.causas.items():
                    causas[k] += v
                for k, v in f.contagens.items():
                    tot[k] += v
                for k, v in f.exemplos.items():
                    exemplos.setdefault(k, [])
                    if len(exemplos[k]) < 5:
                        exemplos[k] += v[:1]
                k = _chave(f)
                if k not in vistos:
                    if len(vistos) >= max_estados:
                        truncou = True
                        continue
                    vistos.add(k)
                    fila.append(f)
    return {"n_estados": n_est, "completo": not truncou, "contagens": dict(tot),
            "matriz": {f"{c}/{t}/deveria={d}/aceitou={a}": n for (c, t, d, a), n in sorted(matriz.items())},
            "causas": {f"{t}/{c}": n for (t, c), n in sorted(causas.items())}, "exemplos": exemplos,
            "params": dict(nome=nome, N=N, R=R, max_estados=max_estados)}
