"""
mutantes_numba.py -- versoes do nucleo numba (numba_nucleo.py) com UM defeito injetado, para os testes de mutacao (mutantes.py).

modulo(nome) -> modulo compilado a partir do codigo de numba_nucleo.py (cache desligado) com as funcoes indicadas redefinidas:
  on_lattice_true    on_lattice sempre True
  on_lattice_false   on_lattice sempre False
  sem_verificacao    _simplify (hexagono) aplica o merge SEM conferir vizinhos, escalas nem rede (escala limitada a 0)
  simplify4_sem_viz  _simplify4 aplica o merge SEM conferir vizinhos nem escalas (mantem mate e rede)
  semi_trocado       _simplify correto, mas o semi que volta tem tipo k em vez de (k+3)%6
(`ordem_de_F` nao se aplica: F itera por chave.)  Os mutantes das classes Python mexem em metodos Python e nao alcancam o njit;
estes mexem no proprio codigo compilado.
"""
import types

from malha_hex.nuvem import numba_nucleo

NOMES = ("on_lattice_true", "on_lattice_false", "sem_verificacao", "simplify4_sem_viz", "semi_trocado")

_DEC = """
@njit(cache=False)
def _dec(x):
    return x - 1 if x > 0 else 0
"""

_EXTRA = {
    "on_lattice_true": "\n@njit(cache=False)\ndef on_lattice(par, c, s):\n    return True\n",
    "on_lattice_false": "\n@njit(cache=False)\ndef on_lattice(par, c, s):\n    return False\n",
    "sem_verificacao": """
@njit(cache=False)
def _simplify(tab, par, OFF, c, v):
    s = v >> 3
    for k in range(6):
        h = c + OFF[s, k]
        fh = tget(tab, h)
        if fh >= 0:
            ht = fh & 7
            hs = fh >> 3
            if ht == k:
                delete(tab, par, h)
            elif ht == 6:
                put(tab, par, h, (_dec(hs) << 3) | ((k + 3) % 6))
    put(tab, par, c, (_dec(s) << 3) | 6)
    return True
""",
    "simplify4_sem_viz": """
@njit(cache=False)
def _simplify4(tab, par, OFF, c, v):
    t = v & 7
    s = v >> 3
    if tget(tab, c + OFF[s + 1, t]) >= 0 or not on_lattice(par, c, s):
        return False
    for j in range(2, 5):
        k = (t + j) % 6
        h = c + OFF[s + 1, k]
        fh = tget(tab, h)
        if fh >= 0:
            ht = fh & 7
            hs = fh >> 3
            if ht == k:
                delete(tab, par, h)
            elif ht == 6:
                put(tab, par, h, (_dec(hs) << 3) | ((k + 3) % 6))
    put(tab, par, c, (_dec(s) << 3) | t)
    return True
""",
}


def modulo(nome):
    if nome not in NOMES:
        raise ValueError(nome)
    src = open(numba_nucleo.__file__).read().replace("cache=True", "cache=False")
    if nome == "semi_trocado":
        alvo = "            put(tab, par, h, ((s - 1) << 3) | ((k + 3) % 6))"
        assert src.count(alvo) == 1
        src = src.replace(alvo, "            put(tab, par, h, ((s - 1) << 3) | k)")
    else:
        src += _DEC + _EXTRA[nome]      # _dec: o slot so representa escalas 0..31; o mutante nao pode gravar -1
    mod = types.ModuleType("nbcore_" + nome)
    mod.__file__ = numba_nucleo.__file__
    exec(compile(src, "<nbcore_" + nome + ">", "exec"), mod.__dict__)
    return mod
