"""
mutantes.py -- classes com um defeito injetado, para provar que a verificacao de corretude os detecta.

registro(base_nome_mutante) -> dict nome->classe (para leitura.cria(..., classes=registro))
Mutantes (cada um e uma subclasse das tres classes; so o metodo indicado muda):
  on_lattice_true     on_lattice sempre True            (a recusa por rede some)
  on_lattice_false    on_lattice sempre False           (nunca aceita simplify/simplify4)
  sem_verificacao     simplify (hexagono) aplica o merge SEM conferir vizinhos, escalas nem rede
  simplify4_sem_viz   simplify4 aplica o merge SEM conferir vizinhos nem escalas (mantem mate e rede)
  semi_trocado        simplify correto, mas o semi que volta tem tipo k em vez de (k+3)%6
  ordem_de_F          simplify correto, mas apaga e reinsere a chave c em F (muda so a ordem de iteracao)
"""

from malha_hex import nuvem as H
from malha_hex import leitura

NOMES = ("on_lattice_true", "on_lattice_false", "sem_verificacao", "simplify4_sem_viz", "semi_trocado", "ordem_de_F")


def _escreve(mesh, a, t, s):
    """grava (t, s) na ancora a, na representacao da classe"""
    v = mesh.F.get(a)
    if v is None:
        nome = "byte" if not mesh.F else ("byte" if isinstance(next(iter(mesh.F.values())), int) else leitura.nome_de(mesh))
    else:
        nome = "byte" if isinstance(v, int) else ("dotted" if isinstance(v, dict) else "slots")
    if nome == "byte":
        mesh.F[a] = (s << 3) | t
    elif nome == "dotted":
        mesh.F[a] = H.DOTTED({"t": t, "s": s})
    else:
        mesh.F[a] = H.Face(t, s)


def _merge_incond(mesh, c):
    t, s = leitura.par(mesh, c)
    if t == 6:
        viz = [(k, mesh.A(c, s, k)) for k in range(6)]
    else:
        viz = [((t + j) % 6, mesh.A(c, s + 1, (t + j) % 6)) for j in (2, 3, 4)]
    for k, h in viz:
        if h in mesh.F:
            tt, ss = leitura.par(mesh, h)
            if tt == k:
                del mesh.F[h]
            elif tt == 6:
                _escreve(mesh, h, (k + 3) % 6, ss - 1)
    _escreve(mesh, c, 6 if t == 6 else t, s - 1)


def _faz_numba(cls, nome):
    """mutante da classe numba: troca o NUCLEO njit por uma versao com defeito (nbcore_mut)"""
    from malha_hex.corretude import mutantes_numba
    if nome not in mutantes_numba.NOMES:
        return cls                    # ordem_de_F: F itera por chave; nao se aplica
    return type(cls.__name__ + "_" + nome, (cls,), {"CORE": mutantes_numba.modulo(nome)})


def _faz(cls, nome):
    if getattr(cls, "NOME", None) == "numba":
        return _faz_numba(cls, nome)
    if nome == "on_lattice_true":
        return type(cls.__name__ + "_" + nome, (cls,), {"on_lattice": lambda self, c, s: True})
    if nome == "on_lattice_false":
        return type(cls.__name__ + "_" + nome, (cls,), {"on_lattice": lambda self, c, s: False})
    if nome == "sem_verificacao":
        def simplify(self, c):
            if leitura.par(self, c)[0] != 6:
                return False
            _merge_incond(self, c)
            return True
        return type(cls.__name__ + "_" + nome, (cls,), {"simplify": simplify})
    if nome == "simplify4_sem_viz":
        def simplify4(self, c):
            t, s = leitura.par(self, c)
            if t == 6 or s < 0 or self.mate(c) in self.F or not self.on_lattice(c, s):
                return False
            _merge_incond(self, c)
            return True
        return type(cls.__name__ + "_" + nome, (cls,), {"simplify4": simplify4})
    if nome == "semi_trocado":
        def simplify(self, c):
            t, s = leitura.par(self, c) if c in self.F else (None, None)
            pre = {}
            if t == 6:
                for k in range(6):
                    h = self.A(c, s, k)
                    if h in self.F:
                        pre[h] = (k, leitura.par(self, h))
            r = cls.simplify(self, c)
            if r is True:
                for h, (k, (tt, ss)) in pre.items():
                    if tt == 6:
                        _escreve(self, h, k, ss - 1)          # errado: deveria ser (k+3)%6
            return r
        return type(cls.__name__ + "_" + nome, (cls,), {"simplify": simplify})
    if nome == "ordem_de_F":
        def simplify(self, c):
            r = cls.simplify(self, c)
            if r is True:
                v = self.F.pop(c)
                self.F[c] = v
            return r
        return type(cls.__name__ + "_" + nome, (cls,), {"simplify": simplify})
    raise ValueError(nome)


def registro(nome_mutante):
    return {k: _faz(v, nome_mutante) for k, v in H.CLASSES.items()}
