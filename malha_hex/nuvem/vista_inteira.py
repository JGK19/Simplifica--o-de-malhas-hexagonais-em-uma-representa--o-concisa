"""
vista_inteira.py -- VistaComplex: mostra uma malha HexMeshIntKey (chave inteira) com a interface das outras classes
(ancora = complex), para que a verificacao de corretude (oraculo, verificador_geometrico, fuzz, completude, ...) funcione sem alteracao.

  - `F` e uma visao complex -> valor sobre o dict de chaves inteiras: __getitem__/__contains__/__iter__/items
    convertem a chave (pos/chave); uma ancora fora da rede (nao representavel) simplesmente nao esta em F.
  - Os metodos que recebem uma ancora convertem complex -> chave e delegam ao metodo da malha NATIVA;
    quem implementa de fato (subdivide, simplify, ...) e sempre a classe HexMeshIntKey (ou um mutante dela).
  - A(c, s, k) e feito em complex, como nas outras classes (exato, ancoras diadicas).
Nao e usada nos experimentos: la as operacoes e as medidas sao sobre a malha nativa (leitura.cria(..., vista=False)).
"""
from collections.abc import MutableMapping


class _FVista(MutableMapping):
    def __init__(self, nativa):
        self._m = nativa

    def _k(self, z):
        try:
            return self._m.chave(z)
        except ValueError:
            return None

    def __getitem__(self, z):
        k = self._k(z)
        if k is None:
            raise KeyError(z)
        return self._m.F[k]

    def __setitem__(self, z, v):
        self._m.F[self._m.chave(z)] = v

    def __delitem__(self, z):
        k = self._k(z)
        if k is None:
            raise KeyError(z)
        del self._m.F[k]

    def __contains__(self, z):
        k = self._k(z)
        return k is not None and k in self._m.F

    def __iter__(self):
        pos = self._m.pos
        for k in self._m.F:
            yield pos(k)

    def __len__(self):
        return len(self._m.F)

    def items(self):
        pos = self._m.pos
        return ((pos(k), v) for k, v in self._m.F.items())

    def keys(self):
        return iter(self)

    def values(self):
        return self._m.F.values()


class VistaComplex:
    CHAVE_INT = False          # a visao e indexada por complex
    @property
    def NOME(self):
        return self._m.NOME

    def __init__(self, nativa):
        object.__setattr__(self, "_m", nativa)
        object.__setattr__(self, "F", _FVista(nativa))

    # Embrulhos na INSTANCIA (contador_sussner troca subdivide, subdivide4, simplify, simplify4): para que as chamadas internas
    # da malha nativa (refine_rborder -> self.subdivide ...) passem pelo embrulho, ele tambem e instalado na nativa,
    # convertendo chave -> complex. As chamadas da visao a esses primitivos usam o metodo da CLASSE (sem recursao).
    _PRIM = ("subdivide", "subdivide4", "simplify", "simplify4")

    def __setattr__(self, nome, valor):
        object.__setattr__(self, nome, valor)
        if nome in self._PRIM:
            m = self._m
            setattr(m, nome, lambda k, _v=valor, _m=m: _v(_m.pos(k)))

    def __delattr__(self, nome):
        object.__delattr__(self, nome)
        if nome in self._PRIM:
            try:
                delattr(self._m, nome)
            except AttributeError:
                pass

    # atributos escalares e tabelas: leitura direta da malha nativa
    def __getattr__(self, nome):
        return getattr(object.__getattribute__(self, "_m"), nome)

    @property
    def nativa(self):
        return self._m

    def copia_nativa(self):
        novo = type(self._m)(self._m.R, self._m.N, self._m.L, self._m.Lx, self._m.Ly)
        novo.F = self._m.F.copy()
        return VistaComplex(novo)

    # ---- geometria em complex (como nas outras classes) ----
    def A(self, c, s, k):
        return c + self._m.STAR[k] / (2 ** s)

    def lattice(self, a, b):
        return complex(a, b)

    # ---- operacoes sobre uma ancora: converte e delega ----
    def _kc(self, c):
        return self._m.chave(c)

    def get_t(self, c):
        return self._m.get_t(self._kc(c))

    def get_s(self, c):
        return self._m.get_s(self._kc(c))

    def set_ts(self, c, t, s):
        self._m.set_ts(self._kc(c), t, s)

    def mate(self, c):
        return self._m.pos(self._m.mate(self._kc(c)))

    def vertex(self, c, k):
        return self._m.vertex(self._kc(c), k)

    def addface(self, c, t, s):
        self._m.addface(self._kc(c), t, s)

    def baseface(self, c):
        self._m.baseface(self._kc(c))

    def basemesh(self):
        self._m.basemesh()

    def subdivide(self, c):
        return type(self._m).subdivide(self._m, self._kc(c))

    def subdivide4(self, c):
        return type(self._m).subdivide4(self._m, self._kc(c))

    def refine_rborder(self, c):
        return self._m.refine_rborder(self._kc(c))

    def refine(self, c):
        return self._m.refine(self._kc(c))

    def needsrefinement(self, c):
        return self._m.needsrefinement(self._kc(c))

    def dual(self, c, s, k):
        d = self._m.dual(self._kc(c), s, k)
        return None if d is None else self._m.pos(d)

    def on_lattice(self, c, s):
        try:
            k = self._m.chave(c)
        except ValueError:
            return False        # ancora fora da rede de resolucao da classe: nao esta em nenhuma rede de escala <= R+3
        return self._m.on_lattice(k, s)

    def simplify(self, c):
        return type(self._m).simplify(self._m, self._kc(c))

    def simplify4(self, c):
        return type(self._m).simplify4(self._m, self._kc(c))

    def simplify_rborder(self, c):
        return self._m.simplify_rborder(self._kc(c))

    def loadmesh(self, filename):
        self._m.loadmesh(filename)
