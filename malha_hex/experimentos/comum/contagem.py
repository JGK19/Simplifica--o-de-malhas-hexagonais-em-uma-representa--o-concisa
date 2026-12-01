"""
contagem.py -- braco ESTRUTURAL: conta operacoes no dict F por chamada e mede acessos puros.

DictContador(dict): conta __getitem__, get, __contains__, __setitem__, __delitem__, pop, setdefault, e
iteracao/len sao ignorados. So conta acessos a nuvem F (nas Dotted o acesso .t/.s do dicionario da face
nao passa por aqui). Nao cronometrar com ele instalado (o wrapper distorce o tempo).

instala(mesh)               troca mesh.F por um DictContador com o mesmo conteudo (mesma ordem); devolve o contador
ops_por_chamada(mesh, alvos) -> dict(split=[...], simplify=[...]) operacoes de dict por chamada (par inverso)
resumo(lista)               -> dict(media, max, min)
acessos_puros(mesh, chaves, k, rng, gc_modo) -> dict(ns_acerto, ns_falha): custo por F[c] (acerto) e por
    consulta a vizinhos AUSENTES (c in F -> False), em lotes de k, ordem aleatoria; baseline de hardware.
"""
import gc
import time

from malha_hex.experimentos.comum import medida
from malha_hex import leitura
from malha_hex.nuvem.armazem_ordenado import SortedStore

_OPS = ("getitem", "get", "contains", "setitem", "delitem", "pop", "setdefault")


class DictContador(dict):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.n = {k: 0 for k in _OPS}

    def total(self):
        return sum(self.n.values())

    def zera(self):
        for k in self.n:
            self.n[k] = 0

    def __getitem__(self, k):
        self.n["getitem"] += 1
        return dict.__getitem__(self, k)

    def get(self, k, d=None):
        self.n["get"] += 1
        return dict.get(self, k, d)

    def __contains__(self, k):
        self.n["contains"] += 1
        return dict.__contains__(self, k)

    def __setitem__(self, k, v):
        self.n["setitem"] += 1
        dict.__setitem__(self, k, v)

    def __delitem__(self, k):
        self.n["delitem"] += 1
        dict.__delitem__(self, k)

    def pop(self, k, *d):
        self.n["pop"] += 1
        return dict.pop(self, k, *d)

    def setdefault(self, k, d=None):
        self.n["setdefault"] += 1
        return dict.setdefault(self, k, d)


def instala(mesh):
    cont = SortedContador.de_loja(mesh.F) if isinstance(mesh.F, SortedStore) else DictContador(mesh.F)
    mesh.F = cont
    return cont


class SortedContador(SortedStore):
    """Mesmo papel do DictContador para um SortedStore: conta as operacoes de mapa (as mesmas por chamada que no dict,
    porque o algoritmo e o mesmo). So conta; nao cronometrar com ele instalado."""
    @classmethod
    def de_loja(cls, loja):
        c = cls(loja.B)
        c.K, c.V, c.mx, c.n = [type(b)("q", b) for b in loja.K], [bytearray(v) for v in loja.V], list(loja.mx), loja.n
        c.cont = {k: 0 for k in _OPS}
        return c

    @property
    def n_ops(self):
        return self.cont

    def total(self):
        return sum(self.cont.values())

    def zera(self):
        for k in self.cont:
            self.cont[k] = 0

    def __getitem__(self, k):
        self.cont["getitem"] += 1
        return SortedStore.__getitem__(self, k)

    def get(self, k, d=None):
        self.cont["get"] += 1
        return SortedStore.get(self, k, d)

    def __contains__(self, k):
        self.cont["contains"] += 1
        return SortedStore.__contains__(self, k)

    def __setitem__(self, k, v):
        self.cont["setitem"] += 1
        SortedStore.__setitem__(self, k, v)

    def __delitem__(self, k):
        self.cont["delitem"] += 1
        SortedStore.__delitem__(self, k)


def e_contador(F):
    return isinstance(F, (DictContador, SortedContador))


def resumo(v):
    if not v:
        return dict(media=None, max=None, min=None, n=0)
    return dict(media=sum(v) / len(v), max=max(v), min=min(v), n=len(v))


def ops_por_chamada(mesh, alvos):
    """Par inverso com contagem. A malha precisa ter F = DictContador (use instala antes). Devolve as
    listas de operacoes de dict por chamada. A malha volta ao estado inicial."""
    F = mesh.F
    assert e_contador(F)
    sp, sm = [], []
    for c in alvos:
        F.zera()
        mesh.refine_rborder(c)
        sp.append(F.total())
    for c in reversed(alvos):
        F.zera()
        mesh.simplify_rborder(c)
        sm.append(F.total())
    return dict(split=sp, simplify=sm)


def acessos_puros(mesh, chaves, k, rng, gc_modo="off"):
    """Custo (ns) por acesso F[c] a chaves existentes (acerto) e por 'c in F' de chaves ausentes (falha).
    Ausentes: vizinhos deslocados de 1e-3 das chaves (nao existem na rede)."""
    F = mesh.F
    chaves = list(chaves)
    if not chaves:
        return dict(ns_acerto=None, ns_falha=None, n=0)
    rng.shuffle(chaves)
    ch = (chaves * (k // len(chaves) + 1))[:k]
    aus = [c + 1 if isinstance(c, (int, float)) else c + complex(1e-3, 1e-3) for c in ch]   # int: +1 = 2^-FB, fora de toda rede usada
    custo = medida._custo_relogio()
    pc = time.perf_counter_ns
    gc.collect()
    reab = gc.isenabled()
    if gc_modo == "off":
        gc.disable()
    try:
        t0 = pc()
        for c in ch:
            F[c]
        t1 = pc()
        for c in aus:
            c in F
        t2 = pc()
    finally:
        if gc_modo == "off" and reab:
            gc.enable()
    return dict(ns_acerto=(t1 - t0 - custo) / len(ch), ns_falha=(t2 - t1 - custo) / len(ch), n=len(ch))
