"""
propriedades.py -- propriedades do par split/simplify.

prop_identidade(nome, N, R, seed, n_testes, balanceado, classes)
    Em estados aleatorios (construidos por refino/desfazer aleatorios, com ou sem balanceamento), para um
    alvo refinavel c escolhido ao acaso: snapshot e assinatura_ordem antes; refine_rborder(c);
    simplify_rborder(c). Esperado: devolve True, o estado final tem o MESMO snapshot e a MESMA ordem de F.
    Mede (a) aceitacao e (b) identidade, por tipo de alvo ('h' hexagono, 'b' semi de borda) e por
    proveniencia do alvo ('split' se o contador de splits > 0, 'join/base' se for 0).
prop_niveis(nome, N, R, passadas, ordem, seed, classes)
    Refino por PASSADA GLOBAL (malhas.refina_uniforme), foto S_l ao fim de cada passada l. Desfaz passada a
    passada, de l = passadas ate 1; ordem: 'inversa' (as faces refinadas na passada, em ordem inversa) ou
    'varredura_aleatoria' (varreduras em ordem aleatoria sobre as faces de escala equivalente l ate nenhuma
    aceite). Esperado: apos desfazer a passada l, o estado e igual a S_{l-1}.
"""
import random

from malha_hex.util import balanco
from malha_hex import leitura
from malha_hex.util import malhas
from malha_hex.corretude.sessao import Sessao


def _prepara(nome, N, R, rnd, balanceado, classes, n_passos=40):
    m = leitura.cria(nome, R, N, classes=classes)
    S = Sessao(m, checker=False)
    for _ in range(n_passos):
        al = leitura.alvos(m)
        if not al:
            break
        c = rnd.choice(al)
        if rnd.random() < 0.65 and balanco.pode_refinar(m, c):
            S.refina(c)
        else:
            S.tenta_simplify(c)
        if balanceado and rnd.random() < 0.3:
            balanco.passada(m)
    return S


def prop_identidade(nome, N, R, seed, n_testes=200, balanceado=False, classes=None, passos_entre=6):
    rnd = random.Random(seed)
    S = _prepara(nome, N, R, rnd, balanceado, classes)
    m = S.mesh
    cont = {}
    falhas = []

    def inc(chave):
        cont[chave] = cont.get(chave, 0) + 1

    for _ in range(n_testes):
        for _ in range(passos_entre):                       # muda o estado entre testes
            al = leitura.alvos(m)
            c = rnd.choice(al)
            if rnd.random() < 0.65 and balanco.pode_refinar(m, c):
                S.refina(c)
            else:
                S.tenta_simplify(c)
            if balanceado and rnd.random() < 0.3:
                balanco.passada(m)
        al = [c for c in leitura.alvos(m) if balanco.pode_refinar(m, c)]
        if not al:
            continue
        c = rnd.choice(al)
        tipo = leitura.tipo_alvo(m, c)
        prov = "split" if S.ctr.n.get(c, 0) > 0 else "join/base"
        snap0, ord0 = leitura.snapshot(m), leitura.assinatura_ordem(m)
        n0 = dict(S.ctr.n)
        m.refine_rborder(c)
        r = m.simplify_rborder(c)
        chave = f"{tipo}/{prov}"
        inc(chave + "/testes")
        if r is True:
            inc(chave + "/aceitou")
        same = leitura.snapshot(m) == snap0
        same_ord = leitura.assinatura_ordem(m) == ord0
        if same:
            inc(chave + "/identidade")
        if same_ord:
            inc(chave + "/ordem")
        if not (r is True and same and same_ord) and len(falhas) < 5:
            falhas.append((c, tipo, prov, r, same, same_ord))
        if S.ctr.n != n0:
            inc("contador_diferente")
    return {"cont": cont, "falhas": falhas, "seed": seed, "balanceado": balanceado, "nome": nome}


def prop_niveis(nome, N, R, passadas, ordem="inversa", seed=0, classes=None):
    rnd = random.Random(seed)
    m = leitura.cria(nome, R, N, classes=classes)
    S = Sessao(m, checker=False)
    fotos = {0: leitura.snapshot(m)}
    feitos_por_nivel = {}

    def gancho(l, feitos):
        fotos[l] = leitura.snapshot(m)
        feitos_por_nivel[l] = list(feitos)

    malhas.refina_uniforme(S, passadas, apos_passada=gancho)
    res = {"nivel_ok": {}, "faces": {l: len(f) for l, f in fotos.items()}, "ordem": ordem}
    for l in range(passadas, 0, -1):
        if ordem == "inversa":
            for c in reversed(feitos_por_nivel[l]):
                if c in m.F:
                    S.tenta_simplify(c)
        elif ordem == "varredura_aleatoria":
            while True:
                lista = [c for c in leitura.alvos(m) if malhas.escala_eq(m, c) == l]
                rnd.shuffle(lista)
                n = sum(1 for c in lista if c in m.F and leitura.tipo_alvo(m, c) and S.tenta_simplify(c))
                if n == 0:
                    break
        else:
            raise ValueError(ordem)
        res["nivel_ok"][l] = leitura.snapshot(m) == fotos[l - 1]
    res["tudo_ok"] = all(res["nivel_ok"].values())
    res["resumo_sessao"] = S.resumo()["contagens"]
    return res
