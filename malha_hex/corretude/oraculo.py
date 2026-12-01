"""
oraculo.py -- oraculo independente de recusa de simplify/simplify4.

Pergunta respondida: "neste estado, a operacao simplify_rborder(c) DEVERIA ser aceita?".
A resposta NAO usa o codigo de simplify/simplify4/on_lattice das classes. Tres camadas:

  G  (geometria)  o merge e aplicado SEM nenhuma verificacao (merge_incond) sobre uma copia local do
                  estado; depois
                    G_inv : subdividir de novo o resultado reproduz EXATAMENTE o estado original
                            (o merge e o inverso exato de um split) e o resultado tem escala >= 0;
                    G_val : verificador_geometrico aceita a malha resultante (sem sobreposicao, area e perimetro
                            iguais aos da malha base). Opcional (custa O(faces)).
                  G_inv e a definicao de "desfazer um split"; G_val e a pergunta "a malha quebrou?".
                  Para SEMIS de borda G_inv inclui: a aresta longa do semi fundido esta toda no contorno do
                  dominio (longa_na_borda). Essa condicao foi acrescentada porque a conferencia G_inv => G_val
                  achou um estado em que o roundtrip de subdivide4 fechava mas o semi fundido deixava uma juncao
                  em T (aresta longa atravessando uma quina do contorno); ver README2.
                  A implicacao G_inv => G_val e CONFERIDA em toda consulta com checker (contador
                  `incoerencia`), nao assumida.
  C  (contador)   o contador de splits de Sussner (S05), estendido aos semis de borda como o S05 faz
                  (semis de borda sao tratados como hexagonos completos): contador_sussner.py. C = regra do
                  contador (n[c] > 0 e vizinhos conforme o texto). E a referencia com que a verificacao de
                  rede (on_lattice) das classes e comparada.

Decisao do oraculo para a classe:  deveria_aceitar = G_inv  e  C.

Todas as funcoes de estado trabalham sobre um dict LOCAL {ancora: (t, s)} com so as ancoras tocadas
pela operacao (c e as 6 ancoras A(c,s,k) para hexagono; c e as 3 ancoras A(c,s+1,k), k=(t+j)%6,
j=2,3,4, para semi de borda). Isso torna a consulta O(1).
"""

from fractions import Fraction

from malha_hex import leitura
from malha_hex.corretude import verificador_geometrico

STAR = [complex(1, 0), complex(0, 1), complex(-1, 1), complex(-1, 0), complex(0, -1), complex(1, -1)]


def A(c, s, k):
    """mesma conta de HexMesh.A (c + STAR[k] / 2**s), logo as mesmas chaves float"""
    return c + STAR[k] / (2 ** s)


# --------------------------------------------------------------------------- #
# operacoes sobre o dict local                                                 #
# --------------------------------------------------------------------------- #
def ancoras_hex(c, s):
    """anchors tocadas pelo merge/split de um hexagono c de escala s (s e a escala ANTES do merge)"""
    return [c] + [A(c, s, k) for k in range(6)]


def ancoras_semi(c, t, s):
    return [c] + [A(c, s + 1, (t + j) % 6) for j in (2, 3, 4)]


def le_local(mesh, c, tipo=None):
    """dict local {ancora: (t,s)} com as ancoras tocadas por simplify de c (so as que existem em F)"""
    t, s = leitura.par(mesh, c)
    anc = ancoras_hex(c, s) if t == 6 else ancoras_semi(c, t, s)
    return {a: leitura.par(mesh, a) for a in anc if a in mesh.F}


def subdivide_local(loc, c):
    """subdivide(c) de um hexagono (c de escala s): hexagono menor (escala s+1) + 6 semis (k, s) em
    A(c, s+1, k). GEOMETRICO: se ja ha uma face nessa ancora, ela so se une ao semi novo (vira o hexagono
    de escala s+1) se for o semi complementar exato ((k+3)%6, s); qualquer outra coisa e conflito e a
    funcao devolve None (o addface das classes soma 1 sem conferir; aqui conferimos)."""
    out = dict(loc)
    t, s = out[c]
    for k in range(6):
        h = A(c, s + 1, k)
        if h in out:
            if out[h] != ((k + 3) % 6, s):
                return None
            out[h] = (6, s + 1)
        else:
            out[h] = (k, s)
    out[c] = (6, s + 1)
    return out


def subdivide4_local(loc, c):
    """subdivide4(c) de um semi de borda (t, s): 3 semis (k, s+1) em A(c, s+2, k), k=(t+j)%6, j=2,3,4, e
    c passa a escala s+1. Mesma regra de uniao geometrica: o parceiro e ((k+3)%6, s+1), o hexagono resultante
    tem escala s+2."""
    out = dict(loc)
    t, s = out[c]
    for j in (2, 3, 4):
        k = (t + j) % 6
        h = A(c, s + 2, k)
        if h in out:
            if out[h] != ((k + 3) % 6, s + 1):
                return None
            out[h] = (6, s + 2)
        else:
            out[h] = (k, s + 1)
    out[c] = (t, s + 1)
    return out


def merge_incond(loc, c):
    """merge SEM verificacao (nem de vizinhos, nem de escala, nem de rede): em cada ancora vizinha, se ha
    semi do tipo esperado k apaga; se ha hexagono, volta a semi ((k+3)%6, escala-1); o resto fica como esta.
    Depois o centro c vira o hexagono (ou semi) uma escala acima."""
    out = dict(loc)
    t, s = out[c]
    if t == 6:
        viz = [(k, A(c, s, k)) for k in range(6)]
    else:
        viz = [((t + j) % 6, A(c, s + 1, (t + j) % 6)) for j in (2, 3, 4)]
    for k, h in viz:
        if h in out:
            tt, ss = out[h]
            if tt == k:
                del out[h]
            elif tt == 6:
                out[h] = ((k + 3) % 6, ss - 1)
    out[c] = (6, s - 1) if t == 6 else (t, s - 1)
    return out


def longa_na_borda(c, t, s_novo, ref):
    """A aresta LONGA do semi (t, s_novo) de ancora c esta inteira (mesma reta, mesma orientacao) no perimetro
    da malha base `ref`? Um semi so pode ser de borda (e subdivide4/simplify4 so valem) se a aresta longa
    estiver toda no contorno do dominio; do contrario ha uma juncao em T com a face do outro lado."""
    K = verificador_geometrico.escala_K([(c, t, s_novo)])
    poly = verificador_geometrico.poligono(c, t, s_novo, K)
    D = 3 * (1 << K)
    p = (Fraction(poly[3][0], D), Fraction(poly[3][1], D))        # V_{t-1}
    q = (Fraction(poly[0][0], D), Fraction(poly[0][1], D))        # V_t
    dx, dy = q[0] - p[0], q[1] - p[1]
    L2 = dx * dx + dy * dy
    ivs = []
    for (P, Q) in ref.borda:
        ex, ey = Q[0] - P[0], Q[1] - P[1]
        if ex * dy - ey * dx != 0 or (P[0] - p[0]) * dy - (P[1] - p[1]) * dx != 0 or ex * dx + ey * dy <= 0:
            continue
        ivs.append((((P[0] - p[0]) * dx + (P[1] - p[1]) * dy) / L2, ((Q[0] - p[0]) * dx + (Q[1] - p[1]) * dy) / L2))
    ivs.sort()
    cur = Fraction(0)
    for a, b in ivs:
        if a > cur:
            break
        cur = max(cur, b)
    return cur >= 1


def causa_estrutural(loc, c, tipo, ref=None):
    """Primeira condicao ESTRUTURAL que impede o merge (ou None). Escrita a mao, independente de merge_incond.
    Com `ref` e tipo 'b': a aresta longa do semi fundido tem de estar no contorno do dominio."""
    t, s = loc[c]
    if s < 1:
        return "s<1"
    if tipo == "h":
        viz = [(k, A(c, s, k), s - 1, s) for k in range(6)]          # (k, ancora, escala do semi, escala do hexagono)
    else:
        viz = [((t + j) % 6, A(c, s + 1, (t + j) % 6), s, s + 1) for j in (2, 3, 4)]
    for k, h, ssemi, shex in viz:
        if h not in loc:
            return "vizinho_ausente"
        tt, ss = loc[h]
        if tt == k:
            if ss != ssemi:
                return "vizinho_escala"
        elif tt == 6:
            if ss != shex:
                return "vizinho_escala"
        else:
            return "vizinho_tipo"
    if tipo == "b" and ref is not None and not longa_na_borda(c, t, s - 1, ref):
        return "longa_fora_da_borda"
    return None


# --------------------------------------------------------------------------- #
# consulta                                                                     #
# --------------------------------------------------------------------------- #
class _Snap:
    """malha minima (so F com inteiros (s<<3)|t) para o verificador_geometrico julgar um estado hipotetico"""

    def __init__(self, snap):
        self.F = {c: (s << 3) | t for c, (t, s) in snap.items()}


def consulta(mesh, c, contador=None, ref=None, checker=False):
    """Avalia simplify_rborder(c) no estado atual de `mesh` SEM altera-lo. Devolve dict com
    tipo ('h'/'b'), invertivel (G_inv), valida (G_val ou None), C (contador ou None), deveria (G_inv e C),
    causa (str ou None; so quando deveria e False), esperado (dict local do merge) e incoerencia (bool)."""
    tipo = leitura.tipo_alvo(mesh, c)
    if tipo is None:
        return None
    loc = le_local(mesh, c)
    out = merge_incond(loc, c)
    est = causa_estrutural(loc, c, tipo, ref)
    esc_ok = out[c][1] >= 0
    re = (subdivide_local if tipo == "h" else subdivide4_local)(out, c) if esc_ok else None
    inv = bool(esc_ok and re is not None and re == loc)
    if inv and tipo == "b" and ref is not None and not longa_na_borda(c, out[c][0], out[c][1], ref):
        inv = False                                   # inverso so na representacao: o semi fundido deixaria juncao em T
    r = {"tipo": tipo, "invertivel": inv, "esperado": out, "valida": None}
    r["incoerencia"] = inv != (est is None)
    if checker:
        if ref is None:
            raise ValueError("checker=True exige ref (de verificador_geometrico.referencia da malha base)")
        full = leitura.snapshot(mesh)
        full.update(out)
        for a in loc:                                   # ancoras apagadas pelo merge
            if a not in out:
                del full[a]
        r["valida"] = verificador_geometrico.verifica(_Snap(full), ref).ok
        if inv and not r["valida"]:
            r["incoerencia"] = True                     # G_inv deveria implicar G_val
    C = None
    if contador is not None:
        C = contador.esperado(c, loc)
    r["C"] = C
    r["deveria"] = inv and (C if C is not None else True)
    if not r["deveria"]:
        if est is not None:
            r["causa"] = est
        elif not inv:
            r["causa"] = "nao_invertivel"
        else:
            r["causa"] = "politica_contador"
    else:
        r["causa"] = None
    return r
