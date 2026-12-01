"""
balanco.py -- regra de balanceamento de Sussner (Sec. 4.5) como funcoes sobre QUALQUER uma das tres
classes de nuvem/ (Dotted, Slots, Byte). Reimplementacao propria, a partir do texto do artigo e do
comportamento do laco de LOD; NAO importa nada do v9.

Definicoes (as mesmas do laco de LOD do projeto):
  * face avaliavel: hexagono (t=6) ou semi de BORDA (mate A(c,s+1,t) ausente de F);
  * nivel de uma face:  hexagono 2s;  semi de borda 2(s+1);  semi de interior 2s+1;
  * um semi c VIOLA a regra se algum semi vizinho z (face de F que compartilha uma aresta INTEIRA com c)
    tem nivel(z) >= nivel(c) + 2;
  * refine_forced(f): se o mate de f nao existe, subdivide4(f); senao refine_rborder(mate)
    (o semi se une ao do vizinho: hexagono de escala s+1, e o refino continua);
  * passada de balanceamento: toda violacao presente no INICIO da passada e tratada (uma vez) se
    can_refine; violacoes novas ficam para a proxima passada (regra "soft" do LOD).

Vizinhanca: tabela gerada UMA vez por geometria exata (verificador_geometrico.poligono): para cada tipo t (0..6) de
uma face de escala 0, os deslocamentos (dz, ds, nt) com ds em {-1,0,1} tais que a face (c+dz, nt, ds)
tem uma aresta identica (mesmos dois vertices) a uma aresta de (0, t, 0). Para escala s: c + dz/2**s.
E um superconjunto; a consulta confere o par (nt, s+ds) em F.
"""

from malha_hex.corretude import verificador_geometrico
from malha_hex import leitura

_TAB = None
K_TAB = 6


def _arestas(poly):
    n = len(poly)
    out = set()
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        out.add((p, q) if p <= q else (q, p))
    return out


def tabela():
    global _TAB
    if _TAB is not None:
        return _TAB
    tab = {}
    for t in range(7):
        mine = _arestas(verificador_geometrico.poligono(0j, t, 0, K_TAB))
        ent = []
        for ds in (-1, 0, 1):
            for nt in range(7):
                for i in range(-12, 13):
                    for j in range(-12, 13):
                        dz = complex(i * 0.25, j * 0.25)
                        if dz == 0:
                            continue
                        x, y = 1.5 * dz.real, 0.8660254037844386 * (dz.real + 2 * dz.imag)
                        if x * x + y * y > 16.0:
                            continue
                        if mine & _arestas(verificador_geometrico.poligono(dz, nt, ds, K_TAB)):
                            ent.append((dz, ds, nt))
        tab[t] = ent
    _TAB = tab
    return tab


def _ts(mesh, c):
    return leitura.par(mesh, c) if c in mesh.F else None


def mate_de(mesh, c):
    t, s = leitura.par(mesh, c)
    return mesh.A(c, s + 1, t)


def nivel(mesh, c):
    t, s = leitura.par(mesh, c)
    if t == 6:
        return 2 * s
    return 2 * (s + 1) if mate_de(mesh, c) not in mesh.F else 2 * s + 1


def viola(mesh, c):
    t, s = leitura.par(mesh, c)
    if t == 6:
        return False
    lc = nivel(mesh, c)
    for dz, ds, nt in tabela()[t]:
        if nt == 6:
            continue
        z = c + mesh.delta(dz, s) if getattr(mesh, "CHAVE_INT", False) else c + dz / (2 ** s)
        if _ts(mesh, z) == (nt, s + ds) and nivel(mesh, z) >= lc + 2:
            return True
    return False


def violacoes(mesh):
    return [c for c, t, s in list(leitura.faces(mesh)) if t != 6 and viola(mesh, c)]


def pode_refinar(mesh, c):
    t, s = leitura.par(mesh, c)
    return s < (mesh.R if t == 6 else mesh.R - 1)


def refine_forced(mesh, f):
    """Split forcado. Equivale a refine_rborder(x) com x = f (semi sem mate: refine_rborder(f) cai em subdivide4(f))
    ou x = mate de f. Devolve x: a ancora a registrar para desfazer por simplify_rborder(x) em ordem inversa."""
    m = mate_de(mesh, f)
    if m not in mesh.F:
        mesh.subdivide4(f)
        return f
    mesh.refine_rborder(m)
    return m


def passada(mesh, registra=None):
    """Uma passada soft. Devolve (forcados, nao_forcaveis). `registra(x)`, se dado, e chamada com a ancora de cada split forcado."""
    todo = violacoes(mesh)
    forcados = presos = 0
    for f in todo:
        if f not in mesh.F or leitura.par(mesh, f)[0] == 6:
            continue
        if viola(mesh, f):
            if pode_refinar(mesh, f):
                x = refine_forced(mesh, f)
                if registra is not None:
                    registra(x)
                forcados += 1
            else:
                presos += 1
    return forcados, presos
