# Glossário

## Implementações da nuvem de faces (`malha_hex/nuvem/`)

| chave em `CLASSES` (e nos JSON) | classe | arquivo | o que muda |
|---|---|---|---|
| `dotted` | `HexMeshDotted` | `pontilhada.py` | face = `{t, s}` num dicionário com acesso por ponto |
| `slots` | `HexMeshSlots` | `slots.py` | face = objeto `Face(t, s)` com `__slots__` |
| `byte` | `HexMeshByte` | `byte.py` | face = um inteiro `(s<<3)\|t` |
| `intkey` | `HexMeshIntKey` | `chave_inteira.py` | chave do dicionário = inteiro (ponto fixo) em vez de `complex` |
| `floatkey` | `HexMeshFloatKey` | `chave_float.py` | a mesma chave inteira guardada como `float` |
| `sorted` | `HexMeshSorted` | `ordenada.py` | dicionário trocado por `SortedStore` (`armazem_ordenado.py`) |
| `numba` | `HexMeshNumba` | `numba_malha.py` | nuvem como um array `int64` (tabela hash) operado por funções `njit` (`numba_nucleo.py`); precisa de Numba |

As chaves (`dotted`, `slots`, …) são os nomes usados nos arquivos JSON e não mudam.

## Experimentos (`malha_hex/experimentos/`)

| módulo | experimento |
|---|---|
| `e1_ciclo.py` | E1: ciclo completo subida (splits) + descida (simplify) e memória |
| `e2_tempo_vs_tamanho.py` | E2: custo por operação × tamanho da malha |
| `e3_split_vs_simplify.py` | E3: custo do split × custo do simplify por estágio |
| `e4_chaves.py` | E4: o acesso ao dicionário depende do tipo da chave? |
| `aa_controle.py` | A/A do grupo de controle |
| `chamada_njit.py` | custo da fronteira Python→njit da classe Numba |
| `campanha.py` | orquestrador serial que roda todos os trabalhos e grava `plano/` |

## Corretude (`malha_hex/corretude/`): experimentos A–H

Dentro de `corretude/executar.py` os experimentos têm letra interna; o arquivo gravado usa o nome.

| letra | arquivo gravado | o que verifica |
|---|---|---|
| A | `fuzz_comum.json` | fuzz comum, matriz de confusão, verificador geométrico a cada 200 operações |
| B | `refino_parcial.json` | refino parcial + balanceamento |
| C | `foco_profundidade.json` | foco em profundidade (R = 13, 14, 16) |
| D | `refino_uniforme.json` | refino uniforme por passada global e desfazer |
| E | `identidade.json` | propriedades: identidade por operação e fotos por nível |
| F | `completude.json` | completude (o ponto fixo volta à base?) real × mutante |
| G | `exaustivo.json` | auditoria exaustiva em malha pequena |
| H | `mutantes.json` | detecção dos mutantes |

## Campos de dados com o nome "fase"

`fase` (checkpoint de memória do E1: `base`, `subida`, `descida`) e `ordem_fases` (ordem split/simplify de um lote) são **campos dos JSON** e foram mantidos para que os leitores continuem funcionando. Não têm relação com as "fases" do projeto.
