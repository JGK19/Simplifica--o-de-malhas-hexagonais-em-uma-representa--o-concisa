"""
numba_malha.py -- HexMeshNumba: a cloud como UM array int64 (tabela hash de enderecamento aberto) operado por funcoes numba (numba_nucleo.py).

Mesma chave inteira de HexMeshIntKey (herdada: chave, pos, delta, vertex, basemesh, loadmesh, OFF, FB, W, chave_bits), mesmo valor
(s << 3) | t, mesmos algoritmos de HexMeshByte. Muda onde as faces moram (NumbaF: tabela numpy em vez de dict) e quem executa as
operacoes quentes (njit). Slot = (chave << 8) | valor: 8 bytes por posicao; carga maxima 2/3, como o dict do CPython.

Tres modos de operacao, escolhidos automaticamente:
  * njit-driver (padrao, F e NumbaF): refine_rborder / simplify_rborder sao as funcoes njit de topo (o que se mede);
  * python-driver: se alguem instala embrulho NA INSTANCIA em subdivide/subdivide4/simplify/simplify4 (ContadorS05, VistaComplex),
    refine_rborder e simplify_rborder passam a ser os de HexMeshByte (Python), que chamam self.subdivide etc. (primitivos njit): assim
    os embrulhos veem todas as chamadas. Ao remover os embrulhos volta ao modo njit;
  * dict (F atribuido a um dict, p.ex. contagem.instala): tudo Python (HexMeshByte) sobre esse dict.
"""
import sys

import numpy as np

from malha_hex.nuvem import numba_nucleo as nb
from malha_hex.nuvem import HexMeshByte, HexMeshIntKey, CLASSES

_PRIM = ("subdivide", "subdivide4", "simplify", "simplify4")
CAP_INICIAL = 1024                      # potencia de 2; limite = 2/3 da capacidade (>= MARGEM)


class NumbaF:
    """F de HexMeshNumba: mapeamento chave(int) -> valor (s<<3)|t sobre a tabela numpy. API de dict (e bytes_total, carga)."""

    def __init__(self, R, FB, W, cap=CAP_INICIAL):
        self.tab = np.full(cap, nb.EMPTY, dtype=np.int64)
        self.par = np.zeros(8, dtype=np.int64)
        self.par[nb.P_R], self.par[nb.P_FB], self.par[nb.P_W] = R, FB, W
        self.par[nb.P_LIM] = (2 * cap) // 3
        self._cb = None                 # chamado apos o crescimento (a malha refaz suas ligacoes)

    # -------- crescimento
    def cresce(self):
        cap = 2 * self.tab.shape[0]
        novo = np.full(cap, nb.EMPTY, dtype=np.int64)
        nb.rehash(self.tab, novo)
        self.tab = novo
        self.par[nb.P_LIM] = (2 * cap) // 3
        if self._cb is not None:
            self._cb()

    def _checa(self):
        if self.par[nb.P_OVF]:
            raise RuntimeError("NumbaF: tabela cheia (MARGEM insuficiente)")

    # -------- mapeamento
    def __getitem__(self, k):
        v = nb.tget(self.tab, k)
        if v < 0:
            raise KeyError(k)
        return v

    def get(self, k, d=None):
        v = nb.tget(self.tab, k)
        return d if v < 0 else v

    def __contains__(self, k):
        return nb.tget(self.tab, k) >= 0

    def __setitem__(self, k, v):
        if not (0 <= v < 256):
            raise ValueError(f"valor fora de 8 bits: {v}")
        while nb.t_put(self.tab, self.par, k, v):
            self.cresce()
        self._checa()

    def __delitem__(self, k):
        if not nb.tdel(self.tab, k):
            raise KeyError(k)
        self.par[nb.P_N] -= 1

    def __len__(self):
        return int(self.par[nb.P_N])

    def _ordenado(self):
        return np.sort(self.tab[self.tab != nb.EMPTY])      # slot = chave<<8|valor: ordenar o slot ordena por chave

    def __iter__(self):
        return iter((self._ordenado() >> 8).tolist())

    def keys(self):
        return iter(self)

    def values(self):
        return iter((self._ordenado() & 255).tolist())

    def items(self):
        s = self._ordenado()
        return zip((s >> 8).tolist(), (s & 255).tolist())

    def __eq__(self, o):
        try:
            return dict(self.items()) == dict(o.items())
        except AttributeError:
            return NotImplemented

    def pop(self, k, *d):
        try:
            v = self[k]
        except KeyError:
            if d:
                return d[0]
            raise
        del self[k]
        return v

    def clear(self):
        self.tab[:] = nb.EMPTY
        self.par[nb.P_N] = 0

    def copy(self):
        n = NumbaF.__new__(NumbaF)
        n.tab, n.par, n._cb = self.tab.copy(), self.par.copy(), None
        return n

    # -------- medidas
    def __sizeof__(self):
        """sys.getsizeof(F) conta a tabela e o vetor de controle (o objeto Python em si e desprezivel), como o do dict conta a sua tabela"""
        return self.bytes_total()

    def bytes_total(self):
        """bytes alocados pela cloud: a tabela e o vetor de controle (a tabela OFF e uma constante da classe, como nas demais)"""
        return int(self.tab.nbytes + self.par.nbytes)

    def carga(self):
        return len(self) / self.tab.shape[0]

    def capacidade(self):
        return int(self.tab.shape[0])


class HexMeshNumba(HexMeshIntKey):
    """Ver o docstring do modulo."""
    NOME = "numba"
    CORE = nb               # modulo com as funcoes njit (os mutantes de teste usam uma versao com defeito, ver mutantes_numba.py)
    ORDEM_F = False         # F itera por chave crescente (como o Sorted), nao por insercao

    def __init__(self, R, N, L, Lx=None, Ly=None):
        object.__setattr__(self, "_nb", False)
        super().__init__(R, N, L, Lx, Ly)
        if self.chave_bits > 55:
            raise ValueError(f"numba: chave de {self.chave_bits} bits nao cabe no slot (limite 55); reduza R ou N")
        if R > 31:
            raise ValueError("numba: s em 5 bits, R <= 31")
        self.OFFa = np.array(self.OFF, dtype=np.int64)
        self.F = NumbaF(self.R, self.FB, self.W)

    # ------------------------------------------------------------------ F e modos
    @property
    def F(self):
        return self._F

    @F.setter
    def F(self, f):
        self._F = f
        if isinstance(f, NumbaF):
            object.__setattr__(self, "_nb", True)
            f._cb = self._liga
            self._liga()
        else:
            object.__setattr__(self, "_nb", False)       # dict (ou contador): tudo em Python
            self._desliga()

    def __setattr__(self, nome, valor):
        object.__setattr__(self, nome, valor)
        if nome == "on_lattice" and self._nb:
            self._F.par[nb.P_ABL] = 1        # ablacao: o nucleo compilado nao enxerga o atributo, entao liga a flag
        if nome in _PRIM and self._nb:
            self._desliga()          # instrumentacao na instancia: composicoes em Python para os embrulhos verem tudo

    def __delattr__(self, nome):
        object.__delattr__(self, nome)
        if nome == "on_lattice" and self._nb:
            self._F.par[nb.P_ABL] = 0
        if nome in _PRIM and self._nb and not any(p in self.__dict__ for p in _PRIM):
            self._liga()

    def _desliga(self):
        for n in ("refine_rborder", "simplify_rborder"):
            self.__dict__.pop(n, None)

    def _liga(self):
        """modo njit-driver: refine_rborder/simplify_rborder da INSTANCIA ligados aos arrays atuais (refeito apos cada crescimento)"""
        if any(p in self.__dict__ for p in _PRIM):
            return
        f = self._F
        par, OFF = f.par, self.OFFa
        core, simp = self.CORE.refine_rborder, self.CORE.simplify_rborder

        def refine_rborder(c):
            # f.tab e lido a CADA chamada: quem guardou este metodo (sondas.lote_par faz `refine = mesh.refine_rborder`) continua
            # valido depois de um crescimento, que troca o vetor
            r = core(f.tab, par, OFF, c)
            if r:
                if r == 1:
                    f.cresce()
                    r = core(f.tab, par, OFF, c)
                if r:
                    f._checa()

        def simplify_rborder(c):
            return simp(f.tab, par, OFF, c)

        self.__dict__["refine_rborder"] = refine_rborder
        self.__dict__["simplify_rborder"] = simplify_rborder

    # ------------------------------------------------------------------ primitivos njit (modo python-driver e uso direto)
    def _topo(self, fn, c):
        f = self._F
        while fn(f.tab, f.par, self.OFFa, c):
            f.cresce()
        f._checa()

    def subdivide(self, c):
        if not self._nb:
            return HexMeshByte.subdivide(self, c)
        self._topo(self.CORE.t_subdivide, c)

    def subdivide4(self, c):
        if not self._nb:
            return HexMeshByte.subdivide4(self, c)
        self._topo(self.CORE.t_subdivide4, c)

    def simplify(self, c):
        if not self._nb:
            return HexMeshByte.simplify(self, c)
        f = self._F
        self.get_t(c)                    # KeyError se ausente, como nas outras classes
        return self.CORE.t_simplify(f.tab, f.par, self.OFFa, c)

    def simplify4(self, c):
        if not self._nb:
            return HexMeshByte.simplify4(self, c)
        f = self._F
        self.get_t(c)
        return self.CORE.t_simplify4(f.tab, f.par, self.OFFa, c)

    def copia_nativa(self):
        novo = type(self)(self.R, self.N, self.L, self.Lx, self.Ly)
        novo.F = self._F.copy()
        return novo


CLASSES["numba"] = HexMeshNumba
