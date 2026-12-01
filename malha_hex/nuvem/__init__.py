"""
nuvem.py -- implementacoes da malha hexagonal adaptativa na representacao
concisa de de Figueiredo (2025), com simplify e a verificacao de rede. Cada
implementacao e uma classe com o seu nome; os experimentos escolhem a classe
por CLASSES e nada mais muda, para que as medidas sejam comparaveis.

    HexMeshDotted   cada face e guardada como  ancora -> {t, s}  (DOTTED).
    HexMeshSlots    copia de HexMeshDotted em que a unica diferenca e a face:
                    ancora -> Face(t, s), com __slots__ (a classe Face e a do
                    arquivo de exemplo). Face so e criada em addface.
    HexMeshByte     copia de HexMeshDotted em que a unica diferenca e onde o par
                    (t, s) e guardado: a ancora continua sendo um complex, mas
                    o valor e um unico inteiro (s<<3)|t, de 3+5 bits, na faixa
                    0..255. Esses inteiros sao unicos do interpretador, e nao
                    ocupam memoria por face. Cada metodo foi reescrito sobre o
                    dict F (ancora -> inteiro), com get_t, get_s e set_ts. Nao
                    ha objeto Face: quem le (t, s) de fora usa get_t e get_s
                    (contagem.faces faz isso para qualquer classe).
    HexMeshIntKey   copia de HexMeshByte em que a unica diferenca e a CHAVE de F: um int com as
                    coordenadas de rede em ponto fixo, em vez de um complex (ver a classe).
    HexMeshFloatKey copia de HexMeshIntKey em que a chave e o MESMO inteiro guardado como float (24 B em vez de 32 B);
                    exige chave_bits <= 53 (inteiro exato em float64).
    HexMeshSorted   copia de HexMeshIntKey em que o dict F e trocado por um SortedStore (armazem_ordenado.py): busca binaria
                    sobre duas colunas ordenadas e blocadas, array('q') de chaves e bytearray de valores.
"""

from malha_hex.nuvem.pontilhada import DOTTED, HexMeshDotted  # noqa: F401
from malha_hex.nuvem.slots import Face, HexMeshSlots  # noqa: F401
from malha_hex.nuvem.byte import HexMeshByte  # noqa: F401
from malha_hex.nuvem.chave_inteira import HexMeshIntKey  # noqa: F401
from malha_hex.nuvem.chave_float import HexMeshFloatKey  # noqa: F401
from malha_hex.nuvem.ordenada import HexMeshSorted  # noqa: F401

# ---------------------------------------------------------------------- #
# registro: nome -> classe                                                #
# ---------------------------------------------------------------------- #
CLASSES = {
    "dotted": HexMeshDotted,
    "slots": HexMeshSlots,
    "byte": HexMeshByte,
    "intkey": HexMeshIntKey,
    "floatkey": HexMeshFloatKey,
    "sorted": HexMeshSorted,
}
# classe numba (opcional: so existe se o numba estiver instalado); registra-se em CLASSES ao ser importada
try:
    from malha_hex.nuvem import numba_malha  # noqa: F401
except ImportError:
    pass
