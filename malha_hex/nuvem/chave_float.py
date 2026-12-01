"""chave_float.py -- HexMeshFloatKey: a mesma chave inteira guardada como float
(trecho de nuvem/; corpo sem alteracao)."""
from malha_hex.nuvem.chave_inteira import HexMeshIntKey


class HexMeshFloatKey(HexMeshIntKey):
    """HexMeshIntKey com a chave guardada como float inteiro-valorado: key_float = float(key_int). Tudo que e aritmetica de
    chave continua exato (somas de inteiros < 2^53 em float64), hash(float integral) == hash(int) (sem colapso) e o objeto
    float ocupa 24 B (o int de ate 2^60 ocupa 32 B). A verificacao de rede converte para int (`int(c)`), custo extra pequeno.
    Limite: chave_bits <= 53 (com N_base = 2, R <= 18); o construtor levanta ValueError se nao couber."""
    NOME = "floatkey"
    LOG_TIPO = "d"

    def __init__(self, R, N, L, Lx=None, Ly=None):
        super().__init__(R, N, L, Lx, Ly)
        if self.chave_bits > 53:
            raise ValueError(f"floatkey: chave de {self.chave_bits} bits nao cabe em float64 (limite 53); reduza R ou N")
        self.OFF = [[float(d) for d in lin] for lin in self.OFF]

    def chave(self, z):
        return float(super().chave(z))

    def pos(self, k):
        return super().pos(int(k))

    def delta(self, dz, s):
        return float(super().delta(dz, s))

    def on_lattice(self, c, s):
        return super().on_lattice(int(c), s)

    def basemesh(self):
        def v(a, b):
            return (a << (self.FB + self.W)) + (b << self.FB)
        b = 0
        for i in range(self.N):
            for j in range(self.N):
                c = b + v(0, j)
                self.baseface(float(self.ORG + c))
                c = c + v(1, 0)
                self.baseface(float(self.ORG + c))
            b = b + v(2, -1)
