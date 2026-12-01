"""
armazem_ordenado.py -- SortedStore: mapa ordenado compacto (chave int64 -> byte) com busca binaria, no lugar de uma tabela hash.

Interface de dict (so o que a malha usa): `in`, `[]`, `[]=`, `del`, get, pop, len, iteracao, keys, values, items, copy.

Estrutura (duas colunas paralelas, em BLOCOS):
    K   lista de blocos de chaves, cada bloco um array('q') ordenado (8 B por chave);
    V   lista de blocos de valores, cada bloco um bytearray (1 B por valor, 0..255), alinhado com o bloco de K;
    mx  lista com a maior chave de cada bloco (indice de primeiro nivel).
Busca: bisect em `mx` (acha o bloco) e bisect dentro do bloco (acha a posicao); ambos em C (modulo bisect).
Insercao/remocao: array.insert / del no bloco (deslocamento de memoria de no maximo B elementos). Bloco com mais de B
elementos e dividido ao meio; bloco com menos de B//4 e fundido com um vizinho se o resultado couber em B//2.
Com B = 1024: busca O(log N) e atualizacao O(B), esta ultima com constante minuscula (memmove); a variante de array
unico (um bloco so, B grande) tem atualizacao O(N) e e usada apenas para demonstrar o custo linear.
Chave: int com |k| < 2^63 (array 'q'); chave fora da faixa levanta OverflowError na insercao.

bytes_total() / __sizeof__: memoria EXATA da estrutura (objeto, as tres listas, cada array, cada bytearray e os ints
de `mx`); nao ha objeto por face. carga(): ocupacao media dos blocos (n / (blocos * B)).
"""
from array import array
from bisect import bisect_left
from sys import getsizeof


class SortedStore:
    def __init__(self, B=1024):
        if B < 4:
            raise ValueError("B >= 4")
        self.B = B
        self.K = []
        self.V = []
        self.mx = []
        self.n = 0

    # ------------------------------------------------------------------ construcao
    @classmethod
    def de(cls, itens, B=1024):
        """Constroi a partir de um mapa ou de pares (chave, valor); blocos preenchidos pela metade (folga para inserir)."""
        s = cls(B)
        pares = sorted(itens.items() if hasattr(itens, "items") else itens)
        h = max(B // 2, 1)
        for i in range(0, len(pares), h):
            ch = pares[i:i + h]
            s.K.append(array("q", [k for k, _ in ch]))
            s.V.append(bytearray(v for _, v in ch))
            s.mx.append(ch[-1][0])
        s.n = len(pares)
        return s

    def copy(self):
        novo = type(self)(self.B)
        novo.K = [array("q", b) for b in self.K]
        novo.V = [bytearray(v) for v in self.V]
        novo.mx = list(self.mx)
        novo.n = self.n
        return novo

    def clear(self):
        self.K, self.V, self.mx, self.n = [], [], [], 0

    # ------------------------------------------------------------------ consulta
    def __contains__(self, k):
        mx = self.mx
        j = bisect_left(mx, k)
        if j == len(mx):
            return False
        b = self.K[j]
        return b[bisect_left(b, k)] == k

    def __getitem__(self, k):
        mx = self.mx
        j = bisect_left(mx, k)
        if j < len(mx):
            b = self.K[j]
            i = bisect_left(b, k)
            if b[i] == k:
                return self.V[j][i]
        raise KeyError(k)

    def get(self, k, d=None):
        mx = self.mx
        j = bisect_left(mx, k)
        if j < len(mx):
            b = self.K[j]
            i = bisect_left(b, k)
            if b[i] == k:
                return self.V[j][i]
        return d

    # ------------------------------------------------------------------ atualizacao
    def __setitem__(self, k, v):
        mx = self.mx
        if not mx:
            self.K.append(array("q", [k]))
            self.V.append(bytearray([v]))
            mx.append(k)
            self.n = 1
            return
        j = bisect_left(mx, k)
        if j == len(mx):
            j -= 1                       # acima de todas as chaves: vai para o ultimo bloco
        b = self.K[j]
        i = bisect_left(b, k)
        if i < len(b) and b[i] == k:
            self.V[j][i] = v
            return
        vb = self.V[j]
        vb.insert(i, v)                  # valor primeiro: se v for invalido, a chave nao e inserida
        try:
            b.insert(i, k)
        except OverflowError:
            del vb[i]
            raise
        self.n += 1
        if k > mx[j]:
            mx[j] = k
        if len(b) > self.B:
            self._divide(j)

    def __delitem__(self, k):
        mx = self.mx
        j = bisect_left(mx, k)
        if j == len(mx):
            raise KeyError(k)
        b = self.K[j]
        i = bisect_left(b, k)
        if b[i] != k:
            raise KeyError(k)
        del b[i]
        del self.V[j][i]
        self.n -= 1
        if not b:
            del self.K[j], self.V[j], mx[j]
            return
        if i == len(b):
            mx[j] = b[-1]
        if len(b) < self.B // 4:
            self._junta(j)

    def pop(self, k, *d):
        try:
            v = self[k]
        except KeyError:
            if d:
                return d[0]
            raise
        del self[k]
        return v

    def _divide(self, j):
        b, v = self.K[j], self.V[j]
        h = len(b) // 2
        b2, v2 = b[h:], v[h:]
        del b[h:], v[h:]
        self.K.insert(j + 1, b2)
        self.V.insert(j + 1, v2)
        self.mx.insert(j + 1, self.mx[j])
        self.mx[j] = b[-1]

    def _junta(self, j):
        K, V, mx, lim = self.K, self.V, self.mx, self.B // 2
        b = K[j]
        if j + 1 < len(K) and len(b) + len(K[j + 1]) <= lim:
            b.extend(K[j + 1])
            V[j].extend(V[j + 1])
            mx[j] = mx[j + 1]
            del K[j + 1], V[j + 1], mx[j + 1]
        elif j > 0 and len(K[j - 1]) + len(b) <= lim:
            K[j - 1].extend(b)
            V[j - 1].extend(V[j])
            mx[j - 1] = mx[j]
            del K[j], V[j], mx[j]

    # ------------------------------------------------------------------ iteracao e tamanho
    def __len__(self):
        return self.n

    def __iter__(self):
        for b in self.K:
            yield from b

    def keys(self):
        return iter(self)

    def values(self):
        for v in self.V:
            yield from v

    def items(self):
        for b, v in zip(self.K, self.V):
            yield from zip(b, v)

    # ------------------------------------------------------------------ memoria
    def bytes_total(self):
        t = object.__sizeof__(self) + getsizeof(self.K) + getsizeof(self.V) + getsizeof(self.mx)
        t += sum(getsizeof(b) for b in self.K) + sum(getsizeof(v) for v in self.V) + sum(getsizeof(x) for x in self.mx)
        return t

    def __sizeof__(self):
        return self.bytes_total()

    def carga(self):
        return self.n / (len(self.K) * self.B) if self.K else 0.0

    def verifica(self):
        """Invariantes (para os testes): ordem estrita, blocos nao vazios e <= B, mx correto, n correto, K e V alinhados."""
        assert len(self.K) == len(self.V) == len(self.mx)
        ant, n = None, 0
        for b, v, m in zip(self.K, self.V, self.mx):
            assert len(b) == len(v) and 0 < len(b) <= self.B and b[-1] == m
            for x in b:
                assert ant is None or x > ant
                ant = x
            n += len(b)
        assert n == self.n
        return True

    def __repr__(self):
        return f"SortedStore(n={self.n}, blocos={len(self.K)}, B={self.B})"
