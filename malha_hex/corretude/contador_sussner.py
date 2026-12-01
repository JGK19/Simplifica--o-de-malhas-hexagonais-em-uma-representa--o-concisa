"""
contador_sussner.py -- o contador de splits de Sussner (2005) como MODELO de referencia.

As classes de nuvem/ NAO guardam contador: a verificacao de rede (`on_lattice`) o substitui. Este modulo
implementa o contador de S05 fora da malha, para comparar a decisao da classe com a do contador.

S05 (Sec. 4.6): "split counter for each full-hexagon, initialized with zero when the hexagon is created.
It is incremented when splitting hexagons and decremented when a hexagon is merged with its six surrounding
semi-hexagons. Only hexagons with a split counter greater than zero can be merged. If one or more of the
neighbors are full-hexagons: if the split counter of a neighbor is zero it will be split into two
semi-hexagons and the merging can be done; if not possible, merging cannot happen."
S05 (Sec. 4.2/4.4): semi-hexagonos de BORDA sao tratados como hexagonos completos (nivel par; podem ser
refinados). Logo o contador vale para hexagonos e para semis de borda; aqui ele e mantido para TODA face
(os semis de interior ficam em 0 e nao sao alvos).

Contador n[a] da face de ancora a (modelo):
  * face criada (inclusive hexagono criado por join): n = 0
  * split da face c (subdivide em hexagono; subdivide4 em semi de borda): n[c] += 1; cada ancora tocada h:
    nao existia -> nasce semi, n[h] = 0; existia (semi) -> join, nasce hexagono, n[h] = 0 e o n antigo fica
    em join_antigo[h]  (DETALHE NOSSO: o S05 nao diz o que o semi quebrado recupera; guardamos o que ele tinha)
  * merge ACEITO em c: n[c] -= 1; cada ancora tocada que existia antes: sumiu de F -> apaga n; continua
    (hexagono quebrado em semi, o "break-up" da Fig. 6b) -> n = join_antigo.pop(a, 0)
  A atualizacao e por DIFERENCA FISICA das ancoras (nao por registro por split): um hexagono nascido da juncao
  de semis de dois splits diferentes pode ser quebrado pelo simplify de um deles, e o outro split continua.

Regra de decisao do contador, `esperado(c, loc)` (loc = dict local {ancora: (t,s)} da consulta):
  n[c] > 0  e, para cada vizinho h do merge (hexagono: A(c,s,k), k=0..5; semi de borda: A(c,s+1,k),
  k=(t+j)%6, j=2,3,4):  h e o semi esperado (tipo k) com a escala certa, OU h e hexagono com a escala certa
  e n[h] == 0 (sera quebrado); hexagono vizinho com n[h] > 0 impede.
  (Escalas certas: hexagono-alvo: semi s-1, hexagono s; semi-alvo: semi s, hexagono s+1.)

O ContadorS05 embrulha, NA INSTANCIA da malha, os quatro primitivos subdivide, subdivide4, simplify,
simplify4 (refine_rborder, simplify_rborder e o balanceamento chamam self.subdivide(...) etc., entao os
embrulhos veem tudo); nada na classe muda. `desinstala()` remove os embrulhos.
`consistente()`: invariante do modelo (chaves de n == chaves de F).
`sem_registro`: quantos merges a classe aceitou em face de contador 0.
"""

from malha_hex import leitura
from malha_hex.corretude import oraculo


class ContadorS05:
    def __init__(self, mesh):
        self.mesh = mesh
        self.n = {c: 0 for c in mesh.F}
        self.join_antigo = {}
        self.sem_registro = 0
        self._orig = {}
        for nome in ("subdivide", "subdivide4", "simplify", "simplify4"):
            self._orig[nome] = getattr(mesh, nome)
            setattr(mesh, nome, getattr(self, "_w_" + nome))

    def desinstala(self):
        for nome in self._orig:
            try:
                delattr(self.mesh, nome)
            except AttributeError:
                pass

    def consistente(self):
        return set(self.n) == set(self.mesh.F)

    # ---------------------------------------------------------------- split
    def _evento_split(self, c, anc, pre):
        self.n[c] += 1
        for h, existia in zip(anc, pre):
            if existia:
                self.join_antigo[h] = self.n.get(h, 0)
            self.n[h] = 0

    def _w_subdivide(self, c):
        t, s = leitura.par(self.mesh, c)
        anc = [oraculo.A(c, s + 1, k) for k in range(6)]
        pre = [a in self.mesh.F for a in anc]
        r = self._orig["subdivide"](c)
        self._evento_split(c, anc, pre)
        return r

    def _w_subdivide4(self, c):
        t, s = leitura.par(self.mesh, c)
        anc = [oraculo.A(c, s + 2, (t + j) % 6) for j in (2, 3, 4)]
        pre = [a in self.mesh.F for a in anc]
        r = self._orig["subdivide4"](c)
        self._evento_split(c, anc, pre)
        return r

    # --------------------------------------------------------------- merge
    def _w_simplify(self, c):
        antes = []
        if c in self.mesh.F:
            antes = [a for a in oraculo.ancoras_hex(c, leitura.par(self.mesh, c)[1]) if a in self.mesh.F]
        r = self._orig["simplify"](c)
        if r is True:
            self._pos_merge(c, antes)
        return r

    def _w_simplify4(self, c):
        antes = []
        if c in self.mesh.F:
            t, s = leitura.par(self.mesh, c)
            antes = [a for a in oraculo.ancoras_semi(c, t, s) if a in self.mesh.F]
        r = self._orig["simplify4"](c)
        if r is True:
            self._pos_merge(c, antes)
        return r

    def _pos_merge(self, c, antes):
        if self.n.get(c, 0) > 0:
            self.n[c] -= 1
        else:
            self.sem_registro += 1
        for a in antes:
            if a == c:
                continue
            if a not in self.mesh.F:
                self.n.pop(a, None)
                self.join_antigo.pop(a, None)
            else:
                self.n[a] = self.join_antigo.pop(a, 0)

    # --------------------------------------------------------------- decisao
    def esperado(self, c, loc):
        """Decisao do contador de S05 para o merge de c (hexagono ou semi de borda)."""
        if self.n.get(c, 0) <= 0:
            return False
        t, s = loc[c]
        if s < 1:
            return False
        if t == 6:
            viz = [(k, oraculo.A(c, s, k), s - 1, s) for k in range(6)]
        else:
            viz = [((t + j) % 6, oraculo.A(c, s + 1, (t + j) % 6), s, s + 1) for j in (2, 3, 4)]
        for k, h, s_semi, s_hex in viz:
            if h not in loc:
                return False
            tt, ss = loc[h]
            if tt == k:
                if ss != s_semi:
                    return False
            elif tt == 6:
                if ss != s_hex or self.n.get(h, 0) != 0:
                    return False
            else:
                return False
        return True
