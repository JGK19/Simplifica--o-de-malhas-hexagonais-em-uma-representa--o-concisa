"""ordenada.py -- HexMeshSorted: F = SortedStore (busca binaria)
(trecho de nuvem/; corpo sem alteracao)."""
from malha_hex.nuvem.chave_inteira import HexMeshIntKey


class HexMeshSorted(HexMeshIntKey):
    """HexMeshIntKey com F = SortedStore (busca binaria em dois arrays blocados) no lugar do dict. Nenhum algoritmo muda:
    todos os metodos operam sobre F por `in`, `[]`, `[]=`, `del`. B_BLOCO e o tamanho maximo de bloco. Chave: int de ate
    63 bits com sinal (array 'q'); o construtor levanta ValueError se chave_bits > 62."""
    NOME = "sorted"
    ORDEM_F = False        # F itera por chave, nao por ordem de insercao (as classes de dict iteram por insercao)
    B_BLOCO = 1024

    def __init__(self, R, N, L, Lx=None, Ly=None):
        super().__init__(R, N, L, Lx, Ly)
        if self.chave_bits > 62:
            raise ValueError(f"sorted: chave de {self.chave_bits} bits nao cabe em array('q'); reduza R ou N")
        from malha_hex.nuvem.armazem_ordenado import SortedStore
        self.F = SortedStore(self.B_BLOCO)
