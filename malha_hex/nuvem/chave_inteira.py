"""chave_inteira.py -- HexMeshIntKey: chave inteira (ponto fixo)
(trecho de nuvem/; corpo sem alteracao)."""
from malha_hex.nuvem.byte import HexMeshByte


# ---------------------------------------------------------------------- #
# HexMeshIntKey: chave INTEIRA (coordenadas de rede em ponto fixo)        #
# ---------------------------------------------------------------------- #
class HexMeshIntKey(HexMeshByte):
    """Copia de HexMeshByte em que a UNICA diferenca e a CHAVE do dict F: em vez de um complex, a ancora
    e um int que empacota as coordenadas de rede [a, b] (as do artigo) em ponto fixo:

        chave = (a_fx << W) + (b_fx + 2^(W-1)),     a_fx = a * 2^FB,  b_fx = b * 2^FB    (inteiros exatos)

    com FB = R + 3 bits fracionarios (as ancoras tem denominador ate 2^(R+2)) e W bits para o campo b. A chave e LINEAR
    em (a, b): a ancora vizinha A(c, s, k) = c + STAR[k]/2^s vira  c + OFF[s][k]  (soma de inteiro, tabela
    pre-calculada), e a verificacao de rede on_lattice vira um teste de bits. Todos os outros metodos (subdivide,
    simplify, refine_rborder, ...) sao os de HexMeshByte, sem alteracao: operam sobre chaves opacas.
    Memoria: um int de ate 2^60 ocupa 32 B, como o complex que ele substitui (chave_bits informa o tamanho);
    o hash de int e o proprio valor (os hashes de complex dessas ancoras colidem em massa).
    Fora da classe (leitura.py), chave <-> complex por chave(z) e pos(k). Limite: |coordenada| < 2^(W-FB-1);
    chave() levanta ValueError se z nao e representavel (denominador > 2^FB ou fora da faixa).
    """
    NOME = "intkey"
    CHAVE_INT = True

    def __init__(self, R, N, L, Lx=None, Ly=None):
        self.R = R
        self.N = N
        self.L = L
        self.Lx = Lx if Lx is not None else L
        self.Ly = Ly if Ly is not None else L

        self.FB = R + 3                          # bits fracionarios das coordenadas
        eb = (2 * N + 4).bit_length()            # |a|, |b| < 2^eb em toda malha de base N x N
        self.W = self.FB + eb + 2                # largura do campo b (com sinal)
        self.BIAS = 1 << (self.W - 1)            # b' = b_fx + BIAS esta em [0, 2^W)
        self.ORG = self.BIAS                     # chave da origem
        self.chave_bits = (self.FB + eb + 1) + self.W

        self.STAR = [complex(1, 0), complex(0, 1), complex(-1, 1), complex(-1, 0), complex(0, -1), complex(1, -1)]
        self.STAR.append(self.STAR[0])
        # delta de chave de cada vetor da estrela, na escala 0, e a tabela OFF[s][k] = delta / 2^s (exato: delta e multiplo de 2^FB)
        sk = [(int(z.real) << (self.FB + self.W)) + (int(z.imag) << self.FB) for z in self.STAR[:6]]
        self.OFF = [[d >> s for d in sk] for s in range(self.FB + 1)]

        self.VERT = self.array(6)
        for k in range(6):
            self.VERT[k] = self.cartesian((0 + self.STAR[k] + self.STAR[k + 1]) / 3)
        self.QUAD = self.array(6)
        for k in range(6):
            self.QUAD[k] = [self.VERT[k], self.VERT[k] / 2, self.VERT[k - 1] / 2, self.VERT[k - 1]]
        self.F = {}

    # ---- conversao chave <-> complex (fora das regioes cronometradas) ----
    def chave(self, z):
        z = complex(z)
        ax, bx = z.real * (1 << self.FB), z.imag * (1 << self.FB)
        if ax != int(ax) or bx != int(bx):
            raise ValueError(f"ancora {z} nao e multiplo de 2^-{self.FB}")
        ax, bx = int(ax), int(bx)
        if not (-self.BIAS <= bx < self.BIAS) or abs(ax) >= (1 << (self.W - 1)):
            raise ValueError(f"ancora {z} fora da faixa da chave")
        return (ax << self.W) + bx + self.BIAS

    def pos(self, k):
        bx = (k & ((1 << self.W) - 1)) - self.BIAS
        ax = k >> self.W
        d = 1 << self.FB
        return complex(ax / d, bx / d)

    def lattice(self, a, b):
        return self.chave(complex(a, b))

    def delta(self, dz, s):
        """delta de chave do deslocamento complex dz / 2^s (dz multiplo de 2^-(FB-s), tipicamente 0.25 * inteiro)"""
        e = self.FB - s
        return (round(dz.real * (1 << e)) << self.W) + round(dz.imag * (1 << e))

    # ancora vizinha: soma de inteiro
    def A(self, c, s, k):
        return c + self.OFF[s][k]

    def vertex(self, c, k):
        t = self.get_t(c)
        s = self.get_s(c)
        z = self.pos(c)
        if t == 6:
            return self.cartesian(z) + self.VERT[k] / (2 ** s)
        else:
            return self.cartesian(z) + self.QUAD[t][k] / (2 ** s) - self.cartesian(self.STAR[t] / (2 ** (s + 1)))

    # c esta na rede de escala s?  a_fx e b_fx multiplos de 2^(FB-s)
    def on_lattice(self, c, s):
        j = self.FB - s
        if j <= 0:
            return True
        m = (1 << j) - 1
        return (c & m) == 0 and ((c >> self.W) & m) == 0

    def basemesh(self):
        def v(a, b):
            return (a << (self.FB + self.W)) + (b << self.FB)
        b = 0
        for i in range(self.N):
            for j in range(self.N):
                c = b + v(0, j)
                self.baseface(self.ORG + c)
                c = c + v(1, 0)
                self.baseface(self.ORG + c)
            b = b + v(2, -1)

    def loadmesh(self, filename):
        self.N = 0
        for line in open(filename):
            if self.N > 0:
                a, b, t, s = list(map(float, line.split(",")))
                self.addface(self.chave(complex(a, b)), int(t), int(s))
            self.N = self.N + 1
