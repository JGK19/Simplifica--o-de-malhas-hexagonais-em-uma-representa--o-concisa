"""
equivalencia.py -- equivalencia entre as classes e gerador de sequencias de operacoes.

Pre-condicao de toda medida: a MESMA sequencia de operacoes, aplicada as tres classes,
tem de dar (a) o mesmo valor de retorno em cada operacao e (b) a mesma malha nos pontos
de verificacao (assinatura canonica e assinatura na ordem de iteracao de F).

Escopo das operacoes (decisao do autor, revista em 2026-11-12): refine_rborder(c) e
simplify_rborder(c) com c ALVO = hexagono (t == 6) ou semi de BORDA (t < 6 sem mate em F);
semis de interior nao sao alvos. Hexagono: subdivide / simplify. Semi de borda: subdivide4 /
simplify4. Refine de hexagono exige s < R; de semi de borda, s < R-1 (regra do LOD).

API
    gera_ops(N, R, n_ops, seed, Lx, Ly, p_refina, p_pilha, L)  -> (ops, info)
        ops = lista de (op, c, esperado): op 'r' (refine) ou 's' (simplify); c complex (alvo valido);
        esperado = retorno da operacao na malha de geracao (None para 'r', bool ou ('EXC', tipo) para 's').
    replay(nome, N, R, ops, ...)    -> dict(retornos, pontos, erros_checker)
    compara(nomes, N, R, ops, ...)  -> dict(ok, divergencias, ...)
    python -m malha_hex.corretude.equivalencia --N 4 --R 8 --ops 20000 --seeds 5      (linha de comando; codigo de saida 1 se divergir)
"""
import argparse
import hashlib
import random
import struct
import sys

from malha_hex.corretude import verificador_geometrico
from malha_hex import leitura


# --------------------------------------------------------------------------- #
# geracao da sequencia                                                         #
# --------------------------------------------------------------------------- #
def _pode_refinar(ref, c, R):
    """Alvo valido de refine_rborder no estado atual e dentro da profundidade:
    hexagono com s < R (subdivide); semi de borda com s < R-1 (subdivide4, mesma regra de can_refine do LOD)."""
    k = leitura.tipo_alvo(ref, c)
    if k is None:
        return False
    s = leitura.par(ref, c)[1]
    return s < R if k == "h" else s < R - 1


def gera_ops(N, R, n_ops, seed, Lx=None, Ly=None, p_refina=0.6, p_pilha=0.5, L=1.0):
    """Gera uma sequencia deterministica aplicando cada operacao a uma malha de geracao
    (classe byte), de modo que cada c e um ALVO valido NO ESTADO em que sera usado.

    Alvos (decisao do autor): hexagonos (t == 6) e semis de BORDA (t < 6 sem mate em F);
    semis de interior nao sao alvos (o LOD nao os avalia diretamente). Com alvo hexagono,
    refine_rborder = subdivide e simplify_rborder = simplify; com semi de borda,
    refine_rborder = subdivide4 e simplify_rborder = simplify4.

    Escolha a cada passo (random.Random(seed)):
      * com probabilidade p_refina: refine_rborder de um alvo escolhido ao acaso entre os
        alvos conhecidos (lista renovada a cada 200 passos) que passa em _pode_refinar
        (ate 20 tentativas); guarda c em `recentes`;
      * senao: simplify_rborder. Com probabilidade 0,8 e `recentes` nao vazia, toma um
        refinado recente (o ultimo com probabilidade p_pilha, senao um ao acaso); caso
        contrario um alvo qualquer (gera recusas: fora da rede, vizinhanca alterada, s < 1).
    Passos sem candidato valido sao descartados (a sequencia pode ter menos de n_ops)."""
    ref = leitura.cria("byte", R, N, L, Lx, Ly)
    rnd = random.Random(seed)
    cands = leitura.alvos(ref)
    recentes = []
    ops = []
    cont = {"refines_hex": 0, "refines_semi_borda": 0,
            "simplify_hex_aceitos": 0, "simplify_hex_recusados": 0,
            "simplify_semi_aceitos": 0, "simplify_semi_recusados": 0}
    for i in range(n_ops):
        if i % 200 == 0:
            cands = leitura.alvos(ref)
        if rnd.random() < p_refina:
            c = None
            for _ in range(20):
                x = rnd.choice(cands)
                if _pode_refinar(ref, x, R):
                    c = x
                    break
            if c is None:
                continue
            tipo = leitura.tipo_alvo(ref, c)
            ref.refine_rborder(c)
            ops.append(("r", c, None))
            recentes.append(c)
            cont["refines_hex" if tipo == "h" else "refines_semi_borda"] += 1
        else:
            c = None
            for _ in range(20):
                if recentes and rnd.random() < 0.8:
                    x = recentes.pop() if rnd.random() < p_pilha else recentes.pop(rnd.randrange(len(recentes)))
                else:
                    x = rnd.choice(cands)
                if leitura.tipo_alvo(ref, x) is not None:
                    c = x
                    break
            if c is None:
                continue
            tipo = leitura.tipo_alvo(ref, c)
            try:
                ret = ref.simplify_rborder(c)
            except Exception as e:  # noqa: BLE001  (a excecao e comportamento comparado; registra e segue)
                ret = ("EXC", type(e).__name__)
            ops.append(("s", c, ret))
            cat = "hex" if tipo == "h" else "semi"
            cont[f"simplify_{cat}_{'aceitos' if ret is True else 'recusados'}"] += 1
    info = dict(cont)
    info["simplify_aceitos"] = cont["simplify_hex_aceitos"] + cont["simplify_semi_aceitos"]
    info["simplify_recusados"] = cont["simplify_hex_recusados"] + cont["simplify_semi_recusados"]
    info["faces_finais"] = len(ref.F)
    info["sha1_sequencia"] = hashlib.sha1(repr(ops).encode()).hexdigest()
    return ops, info


# --------------------------------------------------------------------------- #
# repeticao e comparacao                                                       #
# --------------------------------------------------------------------------- #
def replay(nome, N, R, ops, L=1.0, Lx=None, Ly=None, ckpt=500, classes=None, verificar=False):
    """Aplica `ops` a uma malha nova da classe `nome`. Devolve
        retornos: lista de retornos (excecao -> ('EXC', nome_do_tipo))
        pontos:   lista de (passo, assinatura, assinatura_ordem) a cada `ckpt` e no fim
        erros_checker: lista de (passo, [erros]) se verificar=True (verificador_geometrico com referencia da malha base)"""
    m = leitura.cria(nome, R, N, L, Lx, Ly, classes=classes)
    ref = verificador_geometrico.referencia(m) if verificar else None
    rets, pontos, errs = [], [], []
    n = len(ops)
    for i, (op, c, _) in enumerate(ops):
        try:
            r = m.refine_rborder(c) if op == "r" else m.simplify_rborder(c)
        except Exception as e:  # noqa: BLE001  (a excecao faz parte do comportamento comparado)
            r = ("EXC", type(e).__name__)
        rets.append(r)
        if (i + 1) % ckpt == 0 or i == n - 1:
            pontos.append((i + 1, leitura.assinatura(m), leitura.assinatura_ordem(m)))
            if verificar:
                res = verificador_geometrico.verifica(m, ref)
                if not res.ok:
                    errs.append((i + 1, res.erros))
    return {"retornos": rets, "pontos": pontos, "erros_checker": errs}


def _ordem_f(classes, nome):
    from malha_hex import nuvem
    reg = classes if classes is not None else nuvem.CLASSES
    return getattr(reg[nome], "ORDEM_F", True)


def compara(nomes, N, R, ops, L=1.0, Lx=None, Ly=None, ckpt=500, classes=None, verificar=False):
    """Compara as classes `nomes` (a primeira e a referencia). ok == True se nao ha NENHUMA
    divergencia de retorno, de assinatura, de ordem, e (se verificar) nenhum erro do verificador_geometrico."""
    res = {nm: replay(nm, N, R, ops, L, Lx, Ly, ckpt, classes, verificar) for nm in nomes}
    base = nomes[0]
    div = []
    for nm in nomes[1:]:
        a, b = res[base], res[nm]
        for i, (x, y) in enumerate(zip(a["retornos"], b["retornos"])):
            if x != y:
                div.append(f"{nm}: retorno do passo {i + 1} ({ops[i][0]}) = {y!r}, {base} = {x!r}")
                break
        for pa, pb in zip(a["pontos"], b["pontos"]):
            # a ordem de iteracao de F so e comparavel entre classes de dict (ordem de insercao); o SortedStore itera por chave
            campos = (("assinatura", 1), ("ordem de F", 2)) if _ordem_f(classes, nm) and _ordem_f(classes, base) else (("assinatura", 1),)
            for campo, ia in campos:
                if pa[ia] != pb[ia]:
                    div.append(f"{nm}: {campo} diverge no ponto de verificacao do passo {pa[0]}")
                    break
            else:
                continue
            break
    for nm in nomes:
        for passo, e in res[nm]["erros_checker"]:
            div.append(f"{nm}: verificador_geometrico acusou no passo {passo}: {e[:2]}")
    # o valor esperado (gerado na classe byte) tambem e conferido contra cada classe
    for nm in nomes:
        for i, (op, c, esp) in enumerate(ops):
            if op == "s" and res[nm]["retornos"][i] != esp:
                div.append(f"{nm}: simplify do passo {i + 1} retornou {res[nm]['retornos'][i]!r}, esperado {esp!r}")
                break
    return {"ok": not div, "divergencias": div, "classes": list(nomes), "n_ops": len(ops)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--N", type=int, default=4)
    ap.add_argument("--R", type=int, default=8)
    ap.add_argument("--ops", type=int, default=20000)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--ckpt", type=int, default=500)
    ap.add_argument("--Lx", type=float, default=None)
    ap.add_argument("--Ly", type=float, default=None)
    ap.add_argument("--verifica", action="store_true", help="roda verificador_geometrico em cada ponto de verificacao (mais lento)")
    a = ap.parse_args(argv)
    mal = 0
    for sd in range(a.seeds):
        ops, info = gera_ops(a.N, a.R, a.ops, sd, a.Lx, a.Ly)
        r = compara(leitura.NOMES, a.N, a.R, ops, 1.0, a.Lx, a.Ly, a.ckpt, None, a.verifica)
        print(f"semente {sd}: {'OK' if r['ok'] else 'DIVERGE'}  {info}")
        for d in r["divergencias"][:5]:
            print("   ", d)
        mal += 0 if r["ok"] else 1
    print("RESULTADO:", "todas as classes equivalentes" if not mal else f"{mal} semente(s) com divergencia")
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
