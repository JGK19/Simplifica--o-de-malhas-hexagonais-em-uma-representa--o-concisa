"""slots.py -- HexMeshSlots: ancora -> Face(t, s) com __slots__
(trecho de nuvem/; corpo sem alteracao)."""


class Face:
    """Uma face: tipo t (0..5 semi, 6 hexagono) e escala s.
    __slots__ em vez de dict com notacao de ponto: ~48 B contra ~200 B (E9)."""
    __slots__ = ('t', 's')

    def __init__(self, t, s):
        self.t = t
        self.s = s

    def __repr__(self):
        return f"Face(t={self.t}, s={self.s})"


class HexMeshSlots:
    def __init__(self, R, N, L, Lx=None, Ly=None):
        self.R = R  # profundidade de refinamento
        self.N = N  # tamanho da malha base (basemesh)
        self.L = L  # raio do hexagono

        # Lx, Ly: escalas independentes dos eixos x e y da malha cartesiana
        # (esticamento sem cisalhamento: hexagonos "quase equilateros", como o
        # encaixe na grade do mapa exige). Com Lx == Ly == L (padrao) o
        # hexagono e regular de raio L. A topologia (STAR, A, tipos, escalas)
        # nao depende de Lx, Ly; so cartesian() e, por ela, VERT/QUAD/vertex.
        self.Lx = Lx if Lx is not None else L
        self.Ly = Ly if Ly is not None else L

        # estrela basica de centros vizinhos
        self.STAR = self.array(6 + 1)
        self.STAR[0] = self.lattice(1, 0)
        self.STAR[1] = self.lattice(0, 1)
        self.STAR[2] = self.lattice(-1, 1)
        self.STAR[3] = self.lattice(-1, 0)
        self.STAR[4] = self.lattice(0, -1)
        self.STAR[5] = self.lattice(1, -1)
        self.STAR[6] = self.STAR[0]

        # vertices do hexagono basico
        self.VERT = self.array(6)
        for k in range(6):
            self.VERT[k] = self.cartesian((0 + self.STAR[k] + self.STAR[k + 1]) / 3)

        # vertices do semi-hexagono basico
        self.QUAD = self.array(6)
        for k in range(6):
            self.QUAD[k] = [self.VERT[k], self.VERT[k] / 2, self.VERT[k - 1] / 2, self.VERT[k - 1]]

        # faces
        self.F = {}

    def array(self, n):
        return list(range(n))

    # coordenadas de rede para a base 1+w2, -1+2*w2
    def lattice(self, a, b):
        return complex(a, b)

    # rede -> cartesiano:  x = 1.5*Lx*a ;  y = (sqrt3/2)*Ly*(a + 2b)
    # (para Lx == Ly == L e a mesma conta de L*((a-b) + (a+2b)*w2), w2 = e^{i*pi/3})
    SQRT3_2 = 0.86602540378443864676372317075293618347140262690519031

    def cartesian(self, z):
        a, b = z.real, z.imag
        return complex(1.5 * self.Lx * a, self.SQRT3_2 * self.Ly * (a + 2 * b))

    # ancora vizinha na direcao k, na escala s:  A(c,s,k) = c + STAR[k]/2^s
    def A(self, c, s, k):
        return c + self.STAR[k] / (2 ** s)

    # k-esimo vertice da face de ancora c
    def vertex(self, c, k):
        t = self.F[c].t
        s = self.F[c].s
        if t == 6:
            return self.cartesian(c) + self.VERT[k] / (2 ** s)
        else:
            return self.cartesian(c) + self.QUAD[t][k] / (2 ** s) - self.cartesian(self.A(0, s + 1, t))

    # face adjacente ao semi-hexagono pela aresta mais longa
    def mate(self, c):
        t = self.F[c].t
        s = self.F[c].s
        return self.A(c, s + 1, t)

    # cria a face; se ja existe uma na ancora, os dois semis se unem num hexagono
    def addface(self, c, t, s):
        if c in self.F:
            self.F[c].t = 6
            self.F[c].s = self.F[c].s + 1
        else:
            self.F[c] = Face(t, s)

    def baseface(self, c):
        self.addface(c, 6, 0)

    # malha base: grade hexagonal N x N
    def basemesh(self):
        b = self.lattice(0, 0)
        for i in range(self.N):
            for j in range(self.N):
                c = b + self.lattice(0, j)
                self.baseface(c)
                c = c + self.lattice(1, 0)
                self.baseface(c)
            b = b + self.lattice(2, -1)

    # ------------------------------------------------------------------ #
    # subdivisao                                                          #
    # ------------------------------------------------------------------ #
    # subdivide hexagono: hexagono menor + 6 semi-hexagonos
    def subdivide(self, c):
        s = self.F[c].s
        for k in range(6):
            h = self.A(c, s + 1, k)
            self.addface(h, k, s)
        self.F[c].s = s + 1

    # subdivide semi-hexagono de borda (sem mate)
    def subdivide4(self, c):
        t = self.F[c].t
        s = self.F[c].s
        for j in range(2, 4 + 1):
            k = (t + j) % 6
            h = self.A(c, s + 2, k)
            self.addface(h, k, s + 1)
        self.F[c].s = s + 1

    def needsrefinement(self, v):
        return self.F[v].s < self.R

    # refina respeitando a borda
    def refine_rborder(self, c):
        if self.F[c].t == 6:
            self.subdivide(c)
        else:
            m = self.mate(c)
            if m not in self.F:
                self.subdivide4(c)
            else:
                self.refine_rborder(m)
                assert (self.F[c].t == 6)
                self.refine_rborder(c)

    # refina estendendo a borda
    def refine(self, c):
        if self.F[c].t == 6:
            self.subdivide(c)
        else:
            m = self.mate(c)
            if m not in self.F:
                self.addface(m, 6, self.F[c].s)
            self.refine(m)
            assert (self.F[c].t == 6)
            self.refine(c)

    def dual(self, c, s, k):
        d = self.A(c, s + 1, k)
        if d in self.F:
            return d
        d = self.A(c, s, k)
        if d in self.F:
            return d
        else:
            return None

    # ------------------------------------------------------------------ #
    # simplificacao                                                       #
    # ------------------------------------------------------------------ #
    # verificacao de rede: c pertence a rede de escala s?
    #   Lambda_s = { z : 2^s * Re z e 2^s * Im z sao inteiros }
    # (as ancoras sao racionais diadicos, entao a conta em ponto flutuante e exata)
    def on_lattice(self, c, s):
        k = 2 ** s
        x, y = c.real * k, c.imag * k
        return x == round(x) and y == round(y)

    # Desfaz subdivide(c): hexagono c de escala s >= 1.
    # Devolve True se simplificou; uma recusa nao altera nada.
    def simplify(self, c):
        if self.F[c].t != 6:
            return False
        s = self.F[c].s
        if s < 1:
            return False
        # verificacao de rede: o centro de c tem de estar na rede de escala s-1.
        # Hexagonos nascidos da juncao de dois semis ficam fora dela.
        if not self.on_lattice(c, s - 1):
            return False
        for k in range(6):
            h = self.A(c, s, k)
            if h not in self.F:
                return False
            face = self.F[h]
            if face.t == k:
                if face.s != s - 1:
                    return False
                continue
            elif face.t == 6:
                if face.s != s:
                    return False
            else:
                return False

        for k in range(6):
            h = self.A(c, s, k)
            face = self.F[h]
            if face.t == k:
                del self.F[h]
            else:
                face.t = (k + 3) % 6
                face.s -= 1

        self.F[c].s -= 1
        return True

    # Desfaz subdivide4(c): semi de borda c (sem mate), escala s >= 0.
    # Exige c na rede de escala s (um semi vindo de subdivide4 sempre esta nela).
    def simplify4(self, c):
        t = self.F[c].t
        if t == 6:
            return False
        s = self.F[c].s
        if s < 0 or self.mate(c) in self.F:
            return False
        if not self.on_lattice(c, s):
            return False
        for j in range(2, 4 + 1):
            k = (t + j) % 6
            h = self.A(c, s + 1, k)
            if h not in self.F:
                return False
            face = self.F[h]
            if face.t == k and face.s == s:
                continue
            elif face.t == 6 and face.s == s + 1:
                continue
            else:
                return False

        for j in range(2, 4 + 1):
            k = (t + j) % 6
            h = self.A(c, s + 1, k)
            face = self.F[h]
            if face.t == k:
                del self.F[h]
            else:
                face.t = (k + 3) % 6
                face.s -= 1

        self.F[c].s -= 1
        return True

    # Inverso (por despacho) de refine_rborder:
    #   hexagono          -> simplify
    #   semi de borda     -> simplify4   (sem mate)
    #   semi de interior  -> False       (nao ha passo inverso proprio: ele some
    #                                     quando o hexagono vizinho e simplificado)
    def simplify_rborder(self, c):
        if self.F[c].t == 6:
            return self.simplify(c)
        return self.simplify4(c)

    # carrega malha de um csv (a,b,t,s por linha, com cabecalho)
    def loadmesh(self, filename):
        self.N = 0
        for line in open(filename):
            if self.N > 0:
                a, b, t, s = list(map(float, line.split(",")))
                c = complex(a, b)
                t = int(t)
                s = int(s)
                self.addface(c, t, s)
            self.N = self.N + 1
