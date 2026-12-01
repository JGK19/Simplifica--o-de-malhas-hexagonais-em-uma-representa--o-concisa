"""
verificador_geometrico.py -- verificador geometrico EXATO de malhas hexagonais adaptativas.

Substitui o checker.py da etapa 1. Diferencas:
  * aritmetica INTEIRA (nenhum arredondamento, nenhum limite de profundidade);
  * nao chama mesh.vertex(): os poligonos sao recalculados aqui a partir das formulas
    (e conferidos numericamente contra mesh.vertex() por `confere_vertices`);
  * verifica (1) arestas DIRIGIDAS, (2) conservacao de AREA, (3) perimetro de referencia.

Convencoes
  * Coordenadas de REDE (a, b): c = a + b*i, como as ancoras. O mapa de rede para o plano e
    linear (x = 1.5*Lx*a, y = (sqrt3/2)*Ly*(a+2b)), entao toda a topologia/geometria exata
    pode ser feita em coordenadas de rede, sem depender de Lx, Ly.
  * Os vertices tem denominador 3*2^K. Trabalha-se em inteiros na escala D = 3 * 2**K, com
    K = max(s+1 de todas as faces, expoente do denominador de cada ancora).
  * AREA em "unidades de rede": o hexagono de escala 0 vale 1; hexagono de escala s vale
    4**-s; semi-hexagono de escala s vale 4**-s / 8. (Area real = unidade * (3*sqrt3/2)*Lx*Ly.)
    Calculada pela formula do cadarço com inteiros: area = A2 / (2 * D**2).

Uso
    ref = referencia(malha_base)           # uma vez, na malha inicial
    r = verifica(malha, ref)               # depois de qualquer sequencia de operacoes
    r.ok, r.erros (lista de str, no maximo max_erros), r.stats (dict)

Por que as 3 condicoes juntas garantem ladrilhamento exato (argumento, nao prova formal):
  seja m(x) = numero de faces que contem x. Cada poligono e convexo e orientado
  anti-horario; cruzar uma aresta dirigida (p,q) da direita para a esquerda soma +1 a m.
  Se toda aresta dirigida aparece no maximo UMA vez e (i) tem a aresta oposta (q,p) com
  pontas identicas ou (ii) esta contida e orientada no perimetro de referencia, entao,
  cruzando uma aresta interna, a face da esquerda de (p,q) e a face da esquerda de (q,p)
  compensam-se e m nao muda; cruzando o perimetro, m vai de 0 a 1. Logo m = 1 em todo o
  interior. A area e verificada a parte como conferencia independente.
"""
from dataclasses import dataclass, field
from fractions import Fraction
from math import gcd, sqrt

from malha_hex import leitura

# vetores de rede da estrela (iguais a HexMesh.STAR; STAR[6] == STAR[0])
STAR = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]


# --------------------------------------------------------------------------- #
# geometria exata de uma face                                                  #
# --------------------------------------------------------------------------- #
def _expoente_den(x):
    """x (float diadico) = n / 2**e  ->  e.  Erro se o denominador nao for potencia de 2."""
    n, d = float(x).as_integer_ratio()
    if d & (d - 1):
        raise ValueError(f"coordenada {x!r} nao e diadica")
    return d.bit_length() - 1


def _dy(x, K):
    """x * 2**K como inteiro exato (erro se nao for inteiro)."""
    n, d = float(x).as_integer_ratio()
    e = d.bit_length() - 1
    if d != (1 << e) or e > K:
        raise ValueError(f"coordenada {x!r} exige K >= {e} (K={K})")
    return n << (K - e)


def escala_K(itens):
    """Menor K que torna inteiros todos os vertices. itens: iteravel de (c, t, s)."""
    K = 1
    for c, t, s in itens:
        K = max(K, s + 1, _expoente_den(c.real), _expoente_den(c.imag))
    return K


def _vsoma(j):
    """STAR[j] + STAR[j+1]  (vertice j do hexagono unitario = isso / 3), indices mod 6."""
    a = STAR[j % 6]
    b = STAR[(j + 1) % 6]
    return a[0] + b[0], a[1] + b[1]


def poligono(c, t, s, K):
    """Vertices (inteiros, escala D = 3*2**K), na MESMA ordem de HexMesh.vertex(c, k).

    hexagono (t == 6):  v_k = c + V_k / 2^s,                          V_k = (STAR[k] + STAR[k+1]) / 3
    semi (t em 0..5):   v_k = c + Q_k / 2^s - STAR[t] / 2^(s+1)
                        Q = [V_t, V_t/2, V_{t-1}/2, V_{t-1}]   (indices mod 6)
    Em unidades D: V/2^s -> (STAR[j]+STAR[j+1]) * 2^(K-s);  STAR[t]/2^(s+1) -> 3*STAR[t]*2^(K-s-1).
    """
    X = 3 * _dy(c.real, K)
    Y = 3 * _dy(c.imag, K)
    if t == 6:
        w = 1 << (K - s)
        out = []
        for k in range(6):
            vx, vy = _vsoma(k)
            out.append((X + vx * w, Y + vy * w))
        return out
    h = 1 << (K - s - 1)           # K >= s+1 garantido por escala_K
    w = h * 2
    dx = 3 * STAR[t][0] * h
    dy = 3 * STAR[t][1] * h
    vt = _vsoma(t)
    vt1 = _vsoma(t - 1)
    q = [(vt, w), (vt, h), (vt1, h), (vt1, w)]
    return [(X + v[0] * m - dx, Y + v[1] * m - dy) for v, m in q]


def poligono_cartesiano(pts, D, Lx, Ly):
    """Converte pontos inteiros (escala D) em coordenadas cartesianas float (so para conferencia)."""
    r3 = sqrt(3.0)
    out = []
    for X, Y in pts:
        a, b = X / D, Y / D
        out.append(complex(1.5 * Lx * a, r3 / 2 * Ly * (a + 2 * b)))
    return out


# --------------------------------------------------------------------------- #
# nucleo sobre poligonos (independe de hexagonos: testavel com poligonos quaisquer)          #
# --------------------------------------------------------------------------- #
def _area2(pts):
    a = 0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return a


def analisa(polys, max_erros=20):
    """polys: lista de (rotulo, [pontos inteiros]). Orienta cada poligono no sentido
    anti-horario (invertendo se a area com sinal for negativa) e devolve
        dict(A2=soma das areas dobradas, dirs={aresta dirigida: rotulo}, sem_par=[arestas],
             erros=[str])
    erros: poligono degenerado e aresta dirigida repetida (= sobreposicao)."""
    erros = []
    dirs = {}
    A2 = 0
    for rot, pts in polys:
        a2 = _area2(pts)
        if a2 == 0:
            if len(erros) < max_erros:
                erros.append(f"poligono degenerado (area 0): {rot}")
            continue
        if a2 < 0:
            pts = pts[::-1]
            a2 = -a2
        A2 += a2
        n = len(pts)
        for i in range(n):
            e = (pts[i], pts[(i + 1) % n])
            if e[0] == e[1]:
                if len(erros) < max_erros:
                    erros.append(f"aresta de comprimento zero em {rot}")
                continue
            if e in dirs:
                if len(erros) < max_erros:
                    erros.append(f"aresta dirigida repetida {e}: {dirs[e]} e {rot} (sobreposicao)")
            else:
                dirs[e] = rot
    sem_par = [e for e in dirs if (e[1], e[0]) not in dirs]
    return {"A2": A2, "dirs": dirs, "sem_par": sem_par, "erros": erros}


def _chave_linha(p, q):
    """(dx, dy, off): direcao primitiva COM SINAL e deslocamento da reta; e o parametro
    (produto escalar com a direcao) das duas pontas."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    g = gcd(abs(dx), abs(dy))
    dx //= g
    dy //= g
    off = dx * p[1] - dy * p[0]
    return (dx, dy, off), dx * p[0] + dy * p[1], dx * q[0] + dy * q[1]


def _agrupa_por_reta(arestas):
    g = {}
    for p, q in arestas:
        chave, ta, tb = _chave_linha(p, q)
        g.setdefault(chave, []).append((ta, tb))
    for v in g.values():
        v.sort()
    return g


@dataclass
class Referencia:
    """Area (unidades de rede) e perimetro dirigido da malha inicial, em Fracoes de
    coordenada (independentes de K): cada ponto = (Fraction x, Fraction y)."""
    area: Fraction
    borda: list = field(default_factory=list)   # [((x,y),(x,y)), ...] com Fraction


def referencia_poligonos(polys, D):
    r = analisa(polys)
    if r["erros"]:
        raise ValueError("a malha de referencia ja e invalida: " + "; ".join(r["erros"]))
    borda = [((Fraction(p[0], D), Fraction(p[1], D)), (Fraction(q[0], D), Fraction(q[1], D)))
             for p, q in r["sem_par"]]
    return Referencia(Fraction(r["A2"], 2 * D * D), borda)


def verifica_poligonos(polys, D, ref, max_erros=20):
    """Aplica as 3 condicoes. Devolve (erros, stats)."""
    r = analisa(polys, max_erros)
    erros = list(r["erros"])
    stats = {"area": Fraction(r["A2"], 2 * D * D), "n_borda": len(r["sem_par"]), "n_arestas": len(r["dirs"])}

    def add(msg):
        if len(erros) < max_erros:
            erros.append(msg)

    # (2) area
    if ref is not None and stats["area"] != ref.area:
        add(f"area {stats['area']} != referencia {ref.area} (diferenca {stats['area'] - ref.area})")

    # (3) perimetro: arestas sem par precisam estar contidas e orientadas no perimetro de referencia
    if ref is not None:
        refpts = []
        for (p, q) in ref.borda:
            P = (p[0] * D, p[1] * D)
            Q = (q[0] * D, q[1] * D)
            if any(v.denominator != 1 for v in P + Q):
                raise ValueError("escala D insuficiente para o perimetro de referencia")
            refpts.append(((int(P[0]), int(P[1])), (int(Q[0]), int(Q[1]))))
        gref = _agrupa_por_reta(refpts)
        gcur = _agrupa_por_reta(r["sem_par"])
        for chave, ivs in gcur.items():
            segs = gref.get(chave)
            if segs is None:
                add(f"aresta de borda fora do perimetro (ou com orientacao invertida): reta {chave}")
                continue
            for ta, tb in ivs:
                if not any(a <= ta and tb <= b for a, b in segs):
                    add(f"aresta de borda nao contida no perimetro: reta {chave}, parametros {(ta, tb)}")
            for (a1, b1), (a2, b2) in zip(ivs, ivs[1:]):
                if a2 < b1:
                    add(f"arestas de borda sobrepostas na reta {chave}: {(a1, b1)} e {(a2, b2)}")
        for chave, segs in gref.items():
            comp_ref = sum(b - a for a, b in segs)
            comp_cur = sum(b - a for a, b in gcur.get(chave, []))
            if comp_ref != comp_cur:
                add(f"perimetro nao coberto na reta {chave}: comprimento {comp_cur} de {comp_ref}")
    else:
        # sem referencia: toda aresta sem par e borda; so reportamos o numero
        pass

    # arestas sem par fora do perimetro quando ha referencia ja foram acusadas acima; sem
    # referencia, nao ha como julgar.
    return erros, stats


# --------------------------------------------------------------------------- #
# nivel de malha                                                               #
# --------------------------------------------------------------------------- #
@dataclass
class Resultado:
    ok: bool
    erros: list
    stats: dict


def _polys_da_malha(mesh, smin=0, erros=None, max_erros=20):
    itens = list(leitura.faces(mesh))
    ruins = False
    for c, t, s in itens:
        if not (isinstance(t, int) and 0 <= t <= 6):
            ruins = True
            if erros is not None and len(erros) < max_erros:
                erros.append(f"tipo invalido t={t!r} na ancora {c}")
        if not (isinstance(s, int) and s >= smin):
            ruins = True
            if erros is not None and len(erros) < max_erros:
                erros.append(f"escala invalida s={s!r} na ancora {c}")
    if ruins:
        return None, None
    K = escala_K(itens)
    polys = [((c, t, s), poligono(c, t, s, K)) for c, t, s in itens]
    return polys, 3 * (1 << K)


def referencia(mesh):
    """Referencia (area e perimetro dirigido) de uma malha inicial valida."""
    polys, D = _polys_da_malha(mesh)
    if polys is None:
        raise ValueError("malha de referencia com face invalida")
    return referencia_poligonos(polys, D)


def verifica(mesh, ref=None, max_erros=20, smin=0):
    """Verifica `mesh`. Sem `ref`: so estrutura, poligonos, arestas dirigidas repetidas.
    Com `ref` (de `referencia(malha_inicial)`): tambem area e perimetro."""
    erros = []
    polys, D = _polys_da_malha(mesh, smin, erros, max_erros)
    nh = sum(1 for _, t, _ in leitura.faces(mesh) if t == 6)
    nf = len(mesh.F)
    if polys is None:
        return Resultado(False, erros, {"faces": nf, "hexagonos": nh, "semis": nf - nh})
    e2, st = verifica_poligonos(polys, D, ref, max_erros)
    erros += e2
    st.update({"faces": nf, "hexagonos": nh, "semis": nf - nh, "D": D})
    return Resultado(not erros, erros[:max_erros], st)


def confere_vertices(mesh, tol=1e-9, max_erros=20):
    """Compara, face a face e vertice a vertice, os poligonos exatos deste modulo (convertidos
    para cartesiano com mesh.Lx, mesh.Ly) com mesh.vertex(c, k). Reduz o risco de a
    formula do checker e a da classe terem o mesmo erro. Devolve lista de erros."""
    itens = list(leitura.faces(mesh))
    K = escala_K(itens)
    D = 3 * (1 << K)
    erros = []
    for c, t, s in itens:
        pts = poligono(c, t, s, K)
        cart = poligono_cartesiano(pts, D, mesh.Lx, mesh.Ly)
        for k, z in enumerate(cart):
            v = mesh.vertex(c, k)
            if abs(z - v) > tol * max(1.0, abs(v)):
                if len(erros) < max_erros:
                    erros.append(f"vertice {k} da face (c={c}, t={t}, s={s}): checker {z} != mesh.vertex {v}")
    return erros
