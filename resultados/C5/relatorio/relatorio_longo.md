# Relatório longo: tabelas e figuras do artigo e tabelas de verificação dos números do texto

Gerado em 30/11/2026 22:59 a partir de `resultados/C5` (campanha `C5`, CPython 3.13.2).
Modo da estatística: **completo** (permutações 100.000; bootstrap 10.000; ε = 0.2).
Corretude: `resultados/C5/corretude`. E4 (chaves): `resultados/C5/chaves/e4_chaves_odeio.json`.

Para cada informação numérica do artigo há uma tabela com os valores de cada implementação em função do tamanho N = |F| (ou por implementação, quando a informação não depende de N). Os itens **A…** são as tabelas e figuras do artigo; os itens **E-…** são as tabelas de evidência. Cada item diz de que experimento vem, o que é cada coluna e quais informações do artigo ele permite verificar.

## Índice

- [Seção 4. Implementação](#4) — A1, E-4a, E-4b, E-4c, E-4d, E-4e, E-4f
- [Seção 6.2. Crescimento da malha](#62) — E-6.2a, E-6.2b, E-6.2c
- [Seção 6.3. Configuração](#63) — A2, E-6.3b
- [Seção 6.4. Variável analisada e tolerância](#64) — E-6.4a-split, E-6.4a-simplify, E-6.4b
- [Seção 6.5. Controle, A/A e escolha de ε](#65) — E-6.5a, E-6.5b, E-6.5c, E-6.5d, E-6.5e, E-6.5f, E-6.5g-split, E-6.5g-simplify
- [Seção 7.1. Corretude](#71) — A3, E-7.1a, E-7.1b, E-4b, E-7.1e
- [Seção 7.2. Tempo contra tamanho](#72) — A4, A5, E-7.2a, E-7.2b, E-7.2c1-split, E-7.2c1-simplify, E-7.2c2-split, E-7.2c2-simplify, E-7.2d, E-7.2e-split, E-7.2e-simplify, E-7.2e2, E-7.2f-split-frio, E-7.2f-split-quente, E-7.2f-simplify-frio, E-7.2f-simplify-quente, E-7.2g-split, E-7.2g-simplify, E-7.2h1, E-7.2h2
- [Seção 7.3. Teste de tempo constante](#73) — A6, A7, E-7.3a, E-7.3b, E-7.3c, E-7.3d, E-7.3e, E-7.3f, E-7.3g-split, E-7.3g-simplify, A9, E-7.3h, E-7.3i
- [Seção 7.4. Ciclo completo e memória](#74) — E-7.4a, A10, A11, E-7.4b1, E-7.4b2, E-7.4c
- [Seção 7.5. Custo do simplify e da regra de rede](#75) — A12, A13, E-7.5a, E-7.5b, E-7.5c, E-7.5d1, E-7.5d2, E-7.5d3
- [Seção 7.6. Por que as implementações diferem](#76) — E-7.6a-split, E-7.6a-simplify, E-7.6a-razao, E-7.6b-split, E-7.6b-simplify, E-7.6c
- [Apêndice](#apendice)

<a id="4"></a>

## Seção 4. Implementação

### A1. Implementações da cloud F: bytes dos objetos e total por face

**Experimento:** Medição de objetos (`sys.getsizeof`) feita ao gerar o relatório, mais a memória total da malha medida no ciclo E1 (execução de memória).

**Colunas:** **Chave** e **Valor**: tipo do objeto e, entre parênteses, os bytes que ele ocupa por face. **Total por face**: memória da malha inteira dividida por N, incluindo a tabela do dicionário ou os vetores.

**Como ler:** A soma de chave e valor não é o total: a tabela do dicionário (índice e entradas) também ocupa memória por face.

**Origem dos dados:** Bytes dos objetos: `sys.getsizeof` medido agora, em CPython 3.13.2 (o artigo usa 3.13: as diferenças entre versões aparecem aqui). Total por face: E1 memória, `bytes_malha`/`N` no checkpoint de subida mais próximo de 491 mil faces (tabela do dicionário e vetores incluídos).

**Informações do artigo que esta tabela permite verificar:** 275, 123, 75, 75, 67, 17 e 10 B/face

| Classe | Chave (bytes) | Valor (bytes) | Total por face (B) |
|---|---|---|---|
| Dotted | complex (32) | dicionário por face (200) | 274,7 (N = 491.549) |
| Slots | complex (32) | objeto de dois campos (48) | 122,7 (N = 491.549) |
| Byte | complex (32) | inteiro (0) | 74,7 (N = 491.549) |
| IntKey | int (32) | inteiro (0) | 74,7 (N = 491.549) |
| FloatKey | float (24) | inteiro (0) | 66,7 (N = 491.549) |
| Numba | 56 bits | 8 bits | 17,0 (N = 493.441) |
| Sorted | int em vetor (8) | bytearray (1) | 9,6 (N = 493.441) |


### E-4a. Enumeração exaustiva da menor malha

**Experimento:** Corretude G: enumeração exaustiva dos estados alcançáveis da menor malha.

**Colunas:** **Estados alcançáveis**: malhas distintas visitadas. **Consultas ao simplify**: quantas fusões foram consultadas. **Divergências**: falhas de segurança mais incompletudes contra o oráculo. **Geometricamente válidos recusados pela regra**: fusões válidas pela geometria que a regra de rede (como o contador) recusa.

**Como ler:** As linhas com 'Enumeração completa? não' são malhas maiores, enumeradas até o limite de estados.

**Origem dos dados:** Corretude G: `n_estados`, `contagens.consultas`, `contagens.geo_ok_contador_recusa`, matriz GC.

**Informações do artigo que esta tabela permite verificar:** 8.321 estados; 156.834 consultas sem divergência; 6.168 simplify válidos recusados

| Classe | N/R | Estados alcançáveis | Enumeração completa? | Consultas ao simplify | Divergências | Geometricamente válidos recusados pela regra |
|---|---|---|---|---|---|---|
| Byte | 1/2 | 8.321 | sim | 156.834 | 0 | 6.168 |
| Dotted | 1/2 | 8.321 | sim | 156.834 | 0 | 6.168 |
| Slots | 1/2 | 8.321 | sim | 156.834 | 0 | 6.168 |
| Byte | 1/3 | 60.000 | não | 986.955 | 0 | 3.071 |


### E-4b. Ablação da regra de rede: volta à base com a regra e com Λ substituído por um predicado verdadeiro

**Experimento:** Corretude F: aplicar simplify até o ponto fixo em 60 execuções por família de estados, com a regra e com a regra substituída por um predicado verdadeiro.

**Colunas:** **Com a regra** / **Sem a regra**: execuções que restituíram a malha base.

**Como ler:** A regra é necessária se, sem ela, nem todas as execuções voltam à base.

**Origem dos dados:** Corretude F: `linhas[].retorna_base` das execuções reais e do mutante `on_lattice_true`.

**Informações do artigo que esta tabela permite verificar:** 60 de 60 com a regra; sem a regra: 40, 41, 7, 47 e 49 de 60

| Família de estados | Execuções | Com a regra | Sem a regra (Λ verdadeiro) |
|---|---|---|---|
| uniforme | 60 | 60 de 60 | **40 de 60** |
| parcial | 60 | 60 de 60 | **41 de 60** |
| balanceada | 60 | 60 de 60 | **7 de 60** |
| foco | 60 | 60 de 60 | **47 de 60** |
| foco sem balanceamento | 60 | 60 de 60 | **49 de 60** |


### E-4c. Memória por face: representação e contador

**Experimento:** Aritmética (sem medição).

**Colunas:** **Quantidade**: o que se calcula. **Valor**: o resultado.

**Como ler:** Contas sobre as larguras da representação; o leitor pode refazê-las.

**Origem dos dados:** Aritmética sobre as larguras da representação (Seção 4); não há medição.

**Informações do artigo que esta tabela permite verificar:** 9 bytes por face; o contador elevaria para 10 bytes (11%)

| Quantidade | Valor |
|---|---|
| bits por face (tipo 3 + escala 5) | 8 |
| âncora (dois inteiros) | 64 |
| total por face | 72 bits = 9 bytes |
| contador de ao menos um byte a mais | 80 bits = 10 bytes |
| acréscimo | 11% |


### E-4d. Bytes por face (subida): memória total da malha / N

**Experimento:** E1 (ciclo), execução de memória: memória total da malha (`bytes_malha`) dividida por N em cada fim de estágio da subida.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Cada célula é um único número, calculado a partir das médias. A linha de ≈491 mil faces é a que dá a coluna 'Total por face' da Tabela 1.

**Origem dos dados:** E1 memória: `bytes_malha` / `N`. A tabela do artigo (275, 123, 75, 75, 67, 17, 10 B/face) é a linha do estágio de ≈491 mil faces.

**Informações do artigo que esta tabela permite verificar:** Tabela 1: total por face; Sorted ≈10 B/face; Numba 21 B/face em ≈792 mil

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 284,7 | 132,7 | 84,7 | 84,2 | 76,7 | 192,0 | 19,9 |
| 2 | 139 | 265,7 | 113,7 | 65,7 | 65,5 | 57,7 | 59,4 | 12,9 |
| 3 | 545 | 266,0 | 114,0 | 66,0 | 65,8 | 58,0 | 15,1 | 9,9 |
| 4 | 2.103 | 267,1 | 115,1 | 67,1 | 67,0 | 59,1 | 15,6 | 10,0 |
| 5 | 8.313 | 267,5 | 115,5 | 67,5 | 67,5 | 59,5 | 15,8 | 9,7 |
| 6 | 32.999 | 271,7 | 119,7 | 71,7 | 71,7 | 63,7 | 15,9 | 9,8 |
| 7 | 116.082 | 277,2 | 125,2 | 77,2 | 77,2 | 69,2 | 18,1 | 9,6 |
| 8 | 217.949 | 280,0 | 128,0 | 80,0 | 80,0 | 72,0 | 19,2 | 9,6 |
| 9 | 348.589 | 262,1 | 110,1 | 62,1 | 62,1 | 54,1 | 23,9 | 9,6 |
| 10 | 491.358 | 274,7 | 122,7 | 74,7 | 74,7 | 66,7 | 17,0 | 9,6 |
| 11 | 639.415 | 264,8 | 112,8 | 64,8 | 64,8 | 56,8 | 13,1 | 9,7 |
| 12 | 791.714 | 285,0 | 133,0 | 85,0 | 85,0 | 77,0 | 21,1 | 9,6 |


### E-4e. Numba: tabela de endereçamento aberto (posições de 8 B)

**Experimento:** E1 (ciclo), execução de memória da Numba: tabela de endereçamento aberto no fim de cada estágio da subida.

**Colunas:** **Posições**: tamanho da tabela. **Bytes da tabela por face**: 8 × posições / N. **Fator de carga**: ocupação / posições.

**Como ler:** Uma execução de memória; é a fonte dos dados de memória (o E2 só mede tempo).

**Origem dos dados:** E1 memória da Numba (`e1_numba_*_memoria.json`, 1 execução): `subida[].slots` e `carga`; bytes por face = 8 × posições / N.

**Informações do artigo que esta tabela permite verificar:** tabela de 12 a 24 B/face e carga entre 1/3 e 2/3 (vale a partir de 545 faces)

| Estágio | N | Posições | Bytes da tabela por face | Fator de carga |
|---|---|---|---|---|
| 1 | 43 | 1.024 | 190,5 | 0,04 |
| 2 | 139 | 1.024 | 58,9 | 0,14 |
| 3 | 545 | 1.024 | 15,0 | 0,53 |
| 4 | 2.103 | 4.096 | 15,6 | 0,51 |
| 5 | 8.313 | 16.384 | 15,8 | 0,51 |
| 6 | 32.999 | 65.536 | 15,9 | 0,50 |
| 7 | 116.168 | 262.144 | 18,1 | 0,44 |
| 8 | 218.347 | 524.288 | 19,2 | 0,42 |
| 9 | 350.401 | 1.048.576 | 23,9 | 0,33 |
| 10 | 493.441 | 1.048.576 | 17,0 | 0,47 |
| 11 | 641.171 | 1.048.576 | 13,1 | 0,61 |
| 12 | 793.444 | 2.097.152 | 21,1 | 0,38 |


### E-4f. Largura da chave inteira, 2R + 2e_b + 9 bits (e_b = 4)

**Experimento:** Aritmética (sem medição).

**Colunas:** **R**: profundidade máxima. **Bits da chave**: 2R + 2e_b + 9. As demais colunas dizem se a chave cabe no limite de cada implementação.

**Como ler:** O limite de cada implementação é a largura do tipo que guarda a chave.

**Origem dos dados:** Fórmula do artigo; limites: mantissa do float (53), 55 bits de magnitude na Numba, 62 na Sorted.

**Informações do artigo que esta tabela permite verificar:** 45 bits com R=14; 47 com R=15; 49 com R=16; R ≤ 18 (FloatKey), R ≤ 19 (Numba)

| R | Bits da chave | Cabe em 53 (FloatKey) | Cabe em 55 (Numba) | Cabe em 62 (Sorted) |
|---|---|---|---|---|
| 14 | 45 | sim | sim | sim |
| 15 | 47 | sim | sim | sim |
| 16 | 49 | sim | sim | sim |
| 18 | 53 | sim | sim | sim |
| 19 | 55 | não | sim | sim |


<a id="62"></a>

## Seção 6.2. Crescimento da malha

### E-6.2a. Tamanho N de cada estágio

**Experimento:** E2, todas as classes e execuções.

**Colunas:** **N médio / mínimo / máximo**: tamanho da malha no estágio, entre todas as execuções e classes. **Variação (%)**: (máximo − mínimo)/média.

**Como ler:** A última linha dá a razão entre o maior e o menor N médios, usada no cálculo da margem δ.

**Origem dos dados:** `estagios[].N` de todos os arquivos `e2_*_tempo*.json` (7 classes × execuções).

**Informações do artigo que esta tabela permite verificar:** 12 estágios de 43 a ≈792 mil faces; razão ≈1,8×10⁴; N idêntico nos seis primeiros e variação < 1% nos seis últimos

| Estágio | N médio | N mínimo | N máximo | Variação (%) |
|---|---|---|---|---|
| 1 | 43 | 43 | 43 | 0,00 |
| 2 | 139 | 139 | 139 | 0,00 |
| 3 | 545 | 545 | 545 | 0,00 |
| 4 | 2.103 | 2.103 | 2.103 | 0,00 |
| 5 | 8.313 | 8.313 | 8.313 | 0,00 |
| 6 | 32.999 | 32.999 | 32.999 | 0,00 |
| 7 | 116.082 | 115.971 | 116.191 | 0,19 |
| 8 | 217.949 | 217.565 | 218.347 | 0,36 |
| 9 | 348.589 | 347.566 | 350.401 | 0,81 |
| 10 | 491.358 | 490.162 | 493.441 | 0,67 |
| 11 | 639.415 | 637.276 | 641.283 | 0,63 |
| 12 | 791.714 | 788.931 | 794.343 | 0,68 |
| razão N̄máx/N̄mín | **18.412** |  |  |  |


### E-6.2b. Composição de cada estágio (classe Dotted; o crescimento é o mesmo nas outras)

**Experimento:** E2 (uma classe de referência; a construção da malha é a mesma nas demais).

**Colunas:** **Nível**: nível de refino alcançado. **Operações feitas**: splits executados no estágio (limite de 20.000). **Forçadas (%)**: parcela dos splits impostos pelo balanceamento. **Profundidade média / máxima**: escala das faces.

**Como ler:** Operações abaixo do limite indicam nível concluído; no limite, nível incompleto.

**Origem dos dados:** `nivel`, `ops_feitas`, `ops_forcadas`, `prof_media`, `prof_max` do E2 de Dotted, média entre as execuções.

**Informações do artigo que esta tabela permite verificar:** nível concluído nos seis primeiros; incompleto depois (limite de 20.000); o último estágio atinge a escala 12 (a tabela mostra nível e profundidade máxima)

| Estágio | N | Nível | Operações feitas | Forçadas (%) | Profundidade média | Profundidade máxima |
|---|---|---|---|---|---|---|
| 1 | 43 | 1 | 8 | 0,0 | 1,00 | 1 |
| 2 | 139 | 2 | 43 | 0,0 | 2,00 | 2 |
| 3 | 545 | 3 | 139 | 0,0 | 3,00 | 3 |
| 4 | 2.103 | 4 | 545 | 0,0 | 4,00 | 4 |
| 5 | 8.313 | 5 | 2.103 | 0,0 | 5,00 | 5 |
| 6 | 32.999 | 6 | 8.313 | 0,0 | 6,00 | 6 |
| 7 | 116.082 | 7 | 20.000 | 0,0 | 6,81 | 7 |
| 8 | 217.949 | 8 | 20.000 | 36,8 | 7,18 | 8 |
| 9 | 348.589 | 9 | 20.000 | 59,8 | 7,57 | 9 |
| 10 | 491.358 | 10 | 20.000 | 84,2 | 7,86 | 10 |
| 11 | 639.415 | 11 | 20.000 | 93,5 | 8,07 | 11 |
| 12 | 791.714 | 12 | 20.000 | 97,9 | 8,24 | 12 |


### E-6.2c. Tamanho de uma malha com níveis completos

**Experimento:** Aritmética sobre os estágios de nível concluído de E-6.2a.

**Colunas:** **Faces (N)**: tamanho da malha com o nível concluído. A razão é a de níveis consecutivos.

**Como ler:** O nível 12 completo é extrapolado com a razão, não medido.

**Origem dos dados:** Os seis primeiros estágios (níveis concluídos) de E-6.2a; extrapolação para o nível 12 com a razão entre níveis.

**Informações do artigo que esta tabela permite verificar:** doze níveis completos exigiriam ≈10⁸ faces

| Nível concluído | Faces (N) |
|---|---|
| 1 | 43 |
| 2 | 139 |
| 3 | 545 |
| 4 | 2.103 |
| 5 | 8.313 |
| 6 | 32.999 |
| razão entre níveis consecutivos (6º/5º) | 3,97 |
| nível 12 completo ≈ N₆ × razão⁶ | 129.109.670 |


<a id="63"></a>

## Seção 6.3. Configuração

### A2. Parâmetros efetivos dos experimentos

**Experimento:** Configuração gravada em cada arquivo da campanha e contagem dos arquivos.

**Colunas:** **Parâmetro**: o que foi configurado. **Valor**: o valor usado. **Origem**: de onde o relatório o leu.

**Como ler:** Estes são os valores efetivos desta campanha; o texto do artigo os justifica.

**Origem dos dados:** `meta.config` do primeiro arquivo do E2 e contagem dos arquivos da campanha.

**Informações do artigo que esta tabela permite verificar:** k=100, m=5+1, execuções 8/4/4, controle no nível 4, 30 A/A, buffer 128 MB

| Parâmetro | Valor | Origem |
|---|---|---|
| Estágios (tamanhos distintos) | 12 | campo `n_estagios` |
| Profundidade máxima R | 16 | campo `R` |
| Limite de splits por estágio | 20.000 | campo `max_ops` |
| Passadas de balanceamento | 4 | campo `passadas_balanco` |
| Sondas por lote (k) | 100 | campo `k` |
| Rodadas por malha (m) + aquecimento | 5 + 1 | campos `m`, `aquecimento` |
| Nível do controle | 4 | campo `nivel_controle` |
| Buffer de expulsão da cache (MB) | 128 | campo `buffer_cache_mb` |
| Execuções do E2 (por classe) | 8 | contagem de arquivos de tempo |
| Execuções do E3 (por classe) | 4 | contagem de arquivos |
| Execuções do E1 de tempo (por classe) | 4 | contagem de arquivos |
| Execuções do A/A (por classe) | 30 | contagem de arquivos |
| Semente da campanha | 12345 | campo `semente` |
| Coleta de lixo | off | campo `gc_modo` |


### E-6.3b. Máquina e bibliotecas registradas pela campanha

**Experimento:** Ambiente gravado pela campanha.

**Colunas:** **Campo / Valor**: informação registrada.

**Como ler:** Informação que a campanha não grava (como o tamanho da cache L3) não aparece.

**Origem dos dados:** `ambiente` do primeiro arquivo do E2. O tamanho da cache L3 não é gravado (ver apêndice).

**Informações do artigo que esta tabela permite verificar:** CPython 3.13, 64 bits; Numba 0.68.1; llvmlite 0.50.0; numpy 2.4.3

| Campo | Valor |
|---|---|
| python | 3.13.2 (tags/v3.13.2:4f8bb39, Feb  4 2025, 15:23:48) [MSC v.1942 64 bit (AMD64)] |
| implementacao | CPython |
| so | Windows-11-10.0.26200-SP0 |
| processador | Intel64 Family 6 Model 141 Stepping 1, GenuineIntel |
| cpus | 16 |
| numpy | 2.4.3 |
| numba | 0.68.1 |
| llvmlite | 0.50.0 |


<a id="64"></a>

## Seção 6.4. Variável analisada e tolerância

### E-6.4a-split. Razão Y = T_M/T_C do split (alvo/controle), por tamanho

**Experimento:** E2: razão Y entre o tempo da malha-alvo e o da malha de controle (nível 4), no mesmo lote.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Cada célula é a média entre as execuções, com o desvio-padrão entre parênteses. Y plano ao longo de N indica custo constante.

**Origem dos dados:** E2: `lotes[].alvo.ns_<op>` / `lotes[].controle.ns_<op>`, por execução e estágio (tempo padrão).

**Informações do artigo que esta tabela permite verificar:** Y é a variável analisada

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 1,015 (0,076) | 0,970 (0,070) | 0,961 (0,035) | 1,102 (0,035) | 1,079 (0,122) | 1,207 (0,139) | 0,887 (0,054) |
| 2 | 139 | 1,034 (0,038) | 1,024 (0,119) | 1,000 (0,037) | 1,017 (0,045) | 1,030 (0,042) | 0,903 (0,022) | 0,932 (0,045) |
| 3 | 545 | 0,937 (0,023) | 0,919 (0,049) | 0,914 (0,045) | 0,936 (0,026) | 0,958 (0,036) | 0,902 (0,073) | 0,948 (0,036) |
| 4 | 2.103 | 1,010 (0,029) | 1,009 (0,009) | 0,974 (0,054) | 0,983 (0,068) | 1,025 (0,053) | 0,990 (0,093) | 0,999 (0,043) |
| 5 | 8.313 | 1,136 (0,067) | 1,158 (0,076) | 1,162 (0,090) | 0,981 (0,058) | 0,982 (0,042) | 1,053 (0,056) | 0,979 (0,032) |
| 6 | 32.999 | 2,304 (0,058) | 2,443 (0,119) | 2,446 (0,160) | 1,673 (0,083) | 1,552 (0,087) | 1,173 (0,063) | 1,073 (0,055) |
| 7 | 116.082 | 3,201 (0,253) | 3,349 (0,110) | 3,238 (0,096) | 1,251 (0,154) | 1,310 (0,055) | 1,185 (0,071) | 1,110 (0,031) |
| 8 | 217.949 | 4,332 (0,110) | 4,972 (0,362) | 4,463 (0,238) | 1,346 (0,023) | 1,412 (0,128) | 1,195 (0,053) | 1,158 (0,024) |
| 9 | 348.589 | 5,884 (0,332) | 6,504 (0,390) | 6,089 (0,469) | 1,396 (0,020) | 1,412 (0,091) | 1,304 (0,167) | 1,209 (0,046) |
| 10 | 491.358 | 9,275 (0,734) | 10,354 (0,478) | 10,002 (0,864) | 1,446 (0,090) | 1,397 (0,073) | 1,297 (0,107) | 1,264 (0,040) |
| 11 | 639.415 | 16,951 (0,430) | 19,861 (1,063) | 18,675 (0,696) | 1,535 (0,034) | 1,519 (0,036) | 1,391 (0,063) | 1,196 (0,067) |
| 12 | 791.714 | 14,064 (0,971) | 15,695 (0,396) | 14,446 (0,492) | 1,456 (0,039) | 1,380 (0,146) | 1,292 (0,090) | 1,239 (0,048) |


### E-6.4a-simplify. Razão Y = T_M/T_C do simplify (alvo/controle), por tamanho

**Experimento:** E2: razão Y entre o tempo da malha-alvo e o da malha de controle (nível 4), no mesmo lote.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Cada célula é a média entre as execuções, com o desvio-padrão entre parênteses. Y plano ao longo de N indica custo constante.

**Origem dos dados:** E2: `lotes[].alvo.ns_<op>` / `lotes[].controle.ns_<op>`, por execução e estágio (tempo padrão).

**Informações do artigo que esta tabela permite verificar:** Y é a variável analisada

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 0,964 (0,076) | 0,923 (0,034) | 0,977 (0,017) | 1,202 (0,094) | 1,163 (0,096) | 1,209 (0,146) | 0,913 (0,038) |
| 2 | 139 | 0,981 (0,043) | 0,939 (0,076) | 1,027 (0,045) | 1,083 (0,019) | 1,081 (0,052) | 0,910 (0,041) | 0,942 (0,021) |
| 3 | 545 | 0,940 (0,037) | 0,919 (0,047) | 0,924 (0,041) | 0,967 (0,037) | 1,012 (0,038) | 0,925 (0,050) | 0,932 (0,025) |
| 4 | 2.103 | 0,984 (0,045) | 1,001 (0,018) | 0,989 (0,040) | 0,977 (0,058) | 1,017 (0,031) | 0,992 (0,046) | 0,988 (0,037) |
| 5 | 8.313 | 1,084 (0,044) | 1,149 (0,047) | 1,142 (0,059) | 0,942 (0,030) | 0,931 (0,063) | 1,083 (0,059) | 0,976 (0,031) |
| 6 | 32.999 | 1,678 (0,040) | 1,889 (0,111) | 1,836 (0,053) | 1,071 (0,034) | 1,027 (0,052) | 1,177 (0,054) | 1,044 (0,047) |
| 7 | 116.082 | 2,593 (0,132) | 2,944 (0,084) | 2,969 (0,096) | 1,125 (0,036) | 1,149 (0,020) | 1,193 (0,075) | 1,101 (0,024) |
| 8 | 217.949 | 3,617 (0,101) | 4,233 (0,209) | 3,967 (0,303) | 1,254 (0,054) | 1,249 (0,091) | 1,205 (0,037) | 1,147 (0,033) |
| 9 | 348.589 | 4,548 (0,138) | 5,188 (0,406) | 5,014 (0,265) | 1,268 (0,021) | 1,262 (0,041) | 1,299 (0,160) | 1,203 (0,065) |
| 10 | 491.358 | 7,341 (0,616) | 8,951 (0,315) | 8,507 (0,575) | 1,331 (0,110) | 1,271 (0,058) | 1,302 (0,077) | 1,237 (0,037) |
| 11 | 639.415 | 14,365 (0,484) | 17,253 (0,593) | 16,871 (0,924) | 1,351 (0,037) | 1,344 (0,028) | 1,392 (0,041) | 1,210 (0,037) |
| 12 | 791.714 | 10,603 (0,734) | 13,141 (0,494) | 12,307 (0,605) | 1,318 (0,056) | 1,269 (0,173) | 1,261 (0,080) | 1,211 (0,047) |


### E-6.4b. Margem δ do teste de tolerância

**Experimento:** E2 e ε = 20%.

**Colunas:** **δ = ln(1+ε)/ln(N̄máx/N̄mín)**: a maior inclinação de ln Y contra ln N que ainda cabe na tolerância ε.

**Como ler:** δ é a margem do teste de tolerância.

**Origem dos dados:** E2 (execuções de tempo) e ε escolhido.

**Informações do artigo que esta tabela permite verificar:** δ ≈ 0,0186

| Quantidade | Valor |
|---|---|
| N̄mín | 43 |
| N̄máx | 791.239 |
| ε | 0,20 |
| δ = ln(1+ε)/ln(N̄máx/N̄mín) | 0,0186 |


<a id="65"></a>

## Seção 6.5. Controle, A/A e escolha de ε

### E-6.5a. A/A: β_r por célula

**Experimento:** A/A: o controle contra ele mesmo, 30 execuções por classe.

**Colunas:** **β̄ / dp / mínimo / máximo**: inclinação de ln Y contra ln N em cada execução, resumida por célula.

**Como ler:** Sem efeito do tamanho, β deve oscilar em torno de zero.

**Origem dos dados:** A/A (`aa_*_isolado.json`, 30 execuções): β_r de ln Y contra ln N, controle contra controle.

**Informações do artigo que esta tabela permite verificar:** média de β_r entre −0,0018 e 0,0015; dp entre 0,0037 e 0,0074

| Classe | Operação | Execuções | β̄ | dp | mínimo | máximo |
|---|---|---|---|---|---|---|
| Dotted | split | 30 | −0,0004 | 0,0050 | −0,0102 | 0,0101 |
| Dotted | simplify | 30 | 0,0004 | 0,0046 | −0,0080 | 0,0105 |
| Slots | split | 30 | −0,0010 | 0,0057 | −0,0125 | 0,0125 |
| Slots | simplify | 30 | −0,0004 | 0,0054 | −0,0115 | 0,0122 |
| Byte | split | 30 | 0,0008 | 0,0043 | −0,0092 | 0,0061 |
| Byte | simplify | 30 | 0,0005 | 0,0047 | −0,0098 | 0,0075 |
| IntKey | split | 30 | −0,0011 | 0,0043 | −0,0074 | 0,0085 |
| IntKey | simplify | 30 | −0,0012 | 0,0052 | −0,0105 | 0,0073 |
| FloatKey | split | 30 | 0,0012 | 0,0053 | −0,0064 | 0,0130 |
| FloatKey | simplify | 30 | 0,0015 | 0,0043 | −0,0090 | 0,0080 |
| Numba | split | 30 | −0,0018 | 0,0074 | −0,0168 | 0,0120 |
| Numba | simplify | 30 | −0,0002 | 0,0060 | −0,0121 | 0,0104 |
| Sorted | split | 30 | 0,0004 | 0,0039 | −0,0079 | 0,0074 |
| Sorted | simplify | 30 | 0,0000 | 0,0037 | −0,0088 | 0,0063 |


### E-6.5b. A/A: normalidade de β_r (Shapiro–Wilk)

**Experimento:** A/A.

**Colunas:** **W**: estatística de Shapiro–Wilk sobre os 30 β. **p** e **p (Holm)**: sem e com correção para as 14 células.

**Como ler:** Rejeitar normalidade é p pequeno; o teste t do artigo supõe β aproximadamente normal.

**Origem dos dados:** A/A: Shapiro–Wilk sobre os 30 β_r da célula.

**Informações do artigo que esta tabela permite verificar:** W entre 0,919 e 0,983; p corrigido entre 0,35 e 1,00; nenhuma rejeição

| Classe | Operação | W | p | p (Holm, 14) | Rejeita normalidade? |
|---|---|---|---|---|---|
| Dotted | split | 0,976 | 0,702 | 1,00 | não |
| Dotted | simplify | 0,983 | 0,901 | 1,00 | não |
| Slots | split | 0,969 | 0,521 | 1,00 | não |
| Slots | simplify | 0,982 | 0,874 | 1,00 | não |
| Byte | split | 0,919 | 0,025 | 0,35 | não |
| Byte | simplify | 0,961 | 0,329 | 1,00 | não |
| IntKey | split | 0,940 | 0,088 | 1,00 | não |
| IntKey | simplify | 0,928 | 0,044 | 0,58 | não |
| FloatKey | split | 0,960 | 0,304 | 1,00 | não |
| FloatKey | simplify | 0,965 | 0,403 | 1,00 | não |
| Numba | split | 0,973 | 0,629 | 1,00 | não |
| Numba | simplify | 0,964 | 0,389 | 1,00 | não |
| Sorted | split | 0,979 | 0,799 | 1,00 | não |
| Sorted | simplify | 0,967 | 0,453 | 1,00 | não |


### E-6.5c. A/A: associação entre Y e N

**Experimento:** A/A.

**Colunas:** **ρ̄**: Spearman médio entre Y e N. **p conjunto** e **p (Holm)**: teste de associação. **|ρ̄| por execução**: valor absoluto do ρ̄ médio da célula. A última linha traz a calibração.

**Como ler:** Sob permutabilidade, o desvio-padrão de ρ entre execuções é próximo de 1/√(n−1).

**Origem dos dados:** A/A: teste de associação por permutação; calibração: desvio-padrão de ρ_r entre execuções e autocorrelação de lag 1 de ln Y.

**Informações do artigo que esta tabela permite verificar:** p corrigido = 1,00 nas 14; dp de ρ_r 0,351; autocorrelação −0,083

| Classe | Operação | ρ̄ | p conjunto | p (Holm) | |ρ̄| por execução |
|---|---|---|---|---|---|
| Dotted | split | −0,056 | 0,367 | 1,00 | 0,056 |
| Dotted | simplify | 0,018 | 0,769 | 1,00 | 0,018 |
| Slots | split | −0,039 | 0,520 | 1,00 | 0,039 |
| Slots | simplify | 0,017 | 0,787 | 1,00 | 0,017 |
| Byte | split | 0,020 | 0,749 | 1,00 | 0,020 |
| Byte | simplify | 0,059 | 0,332 | 1,00 | 0,059 |
| IntKey | split | −0,014 | 0,827 | 1,00 | 0,014 |
| IntKey | simplify | −0,034 | 0,577 | 1,00 | 0,034 |
| FloatKey | split | 0,047 | 0,450 | 1,00 | 0,047 |
| FloatKey | simplify | 0,047 | 0,439 | 1,00 | 0,047 |
| Numba | split | −0,107 | 0,082 | 1,00 | 0,107 |
| Numba | simplify | −0,061 | 0,311 | 1,00 | 0,061 |
| Sorted | split | 0,040 | 0,512 | 1,00 | 0,040 |
| Sorted | simplify | −0,012 | 0,846 | 1,00 | 0,012 |
| Calibração |  |  |  |  | dp de ρ_r médio 0,351 (esperado 0,333); autocorr. lag 1 de ln Y −0,083 (esperado −0,100) |


### E-6.5d. A/A: taxa de falso positivo do teste de associação com 8 execuções

**Experimento:** A/A: reamostragem de 8 das 30 execuções (o número de execuções do E2).

**Colunas:** **|ρ̄| observado**: associação média da célula. **Falso positivo (%)**: fração das reamostragens em que o teste de associação rejeitou, quando nada deveria haver.

**Como ler:** O nominal é 5%.

**Origem dos dados:** A/A: reamostragem de 8 das 30 execuções (semente 11); nominal 5%.

**Informações do artigo que esta tabela permite verificar:** taxas de 2,7% a 18,7%; mais de 5% em oito de 14

| Classe | Operação | |ρ̄| observado | Falso positivo (%) |
|---|---|---|---|
| Dotted | split | 0,056 | 8,0 |
| Dotted | simplify | 0,018 | 8,7 |
| Slots | split | 0,039 | 8,7 |
| Slots | simplify | 0,017 | 4,7 |
| Byte | split | 0,020 | 4,0 |
| Byte | simplify | 0,059 | 14,0 |
| IntKey | split | 0,014 | 3,7 |
| IntKey | simplify | 0,034 | 7,7 |
| FloatKey | split | 0,047 | 2,7 |
| FloatKey | simplify | 0,047 | 6,3 |
| Numba | split | 0,107 | 18,7 |
| Numba | simplify | 0,061 | 10,0 |
| Sorted | split | 0,040 | 3,7 |
| Sorted | simplify | 0,012 | 3,3 |


### E-6.5e. A/A: piso de ε e aprovação com ε = 20%

**Experimento:** A/A: reamostragens de 8 execuções.

**Colunas:** **δ mínimo / ε mínimo**: menor margem com que o teste aprova o controle. **Aprovação com ε = 20%**: fração das reamostragens aprovadas. **20% / ε mínimo**: folga entre ε escolhido e o piso.

**Como ler:** O ε escolhido deve estar bem acima do piso do ruído.

**Origem dos dados:** A/A: menor ε com que o teste aprova o controle; aprovação nos 5.000 sorteios.

**Informações do artigo que esta tabela permite verificar:** ε_min entre 3,7% e 7,3%; 20% = 2,7× o maior piso

| Classe | Operação | δ mínimo | ε mínimo (%) | Aprovação com ε = 20% (%) | 20% / ε mínimo |
|---|---|---|---|---|---|
| Dotted | split | 0,0050 | 4,8 | 100,0 | 4,2 |
| Dotted | simplify | 0,0057 | 5,4 | 100,0 | 3,7 |
| Slots | split | 0,0055 | 5,3 | 100,0 | 3,8 |
| Slots | simplify | 0,0057 | 5,5 | 100,0 | 3,7 |
| Byte | split | 0,0050 | 4,7 | 100,0 | 4,2 |
| Byte | simplify | 0,0053 | 5,1 | 100,0 | 3,9 |
| IntKey | split | 0,0042 | 4,0 | 100,0 | 5,0 |
| IntKey | simplify | 0,0044 | 4,2 | 100,0 | 4,8 |
| FloatKey | split | 0,0076 | 7,3 | 100,0 | 2,7 |
| FloatKey | simplify | 0,0059 | 5,7 | 100,0 | 3,5 |
| Numba | split | 0,0065 | 6,3 | 100,0 | 3,2 |
| Numba | simplify | 0,0064 | 6,2 | 100,0 | 3,2 |
| Sorted | split | 0,0047 | 4,5 | 100,0 | 4,5 |
| Sorted | simplify | 0,0039 | 3,7 | 100,0 | 5,4 |


### E-6.5f. Alternativa de crescimento proporcional a ln N

**Experimento:** Aritmética com N do A/A.

**Colunas:** **Quantidade / Valor**.

**Como ler:** Compara o crescimento tolerado se a tolerância fosse proporcional a ln N, em vez de a ln(1+ε).

**Origem dos dados:** Conta a partir de N̄mín e N̄máx do A/A.

**Informações do artigo que esta tabela permite verificar:** ln N̄máx/ln N̄mín = 3,48; ≈ 248%; β ≈ 0,134

| Quantidade | Valor |
|---|---|
| N̄mín / N̄máx do A/A | 43 / 491.549 |
| ln N̄máx / ln N̄mín | 3,48 |
| δ do A/A | 0,0195 |
| δ da alternativa ∝ ln N | 0,1336 |
| ε da alternativa (%) | 248 |
| alternativa / ε escolhido | 12,4 |


### E-6.5g-split. A/A: Y do split por tamanho (controle contra controle)

**Experimento:** A/A: Y de cada execução.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Cada célula é a média entre as execuções, com o desvio-padrão entre parênteses.

**Origem dos dados:** A/A: `aa_*_isolado.json`, 30 execuções por classe.

**Informações do artigo que esta tabela permite verificar:** no A/A, Y não depende de N

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 0,999 (0,058) | 1,003 (0,058) | 0,986 (0,056) | 1,012 (0,066) | 1,005 (0,055) | 0,996 (0,075) | 0,995 (0,044) |
| 2 | 139 | 1,009 (0,047) | 1,017 (0,065) | 0,998 (0,042) | 1,001 (0,061) | 0,972 (0,052) | 1,027 (0,071) | 1,008 (0,054) |
| 3 | 545 | 1,006 (0,053) | 1,007 (0,063) | 0,998 (0,059) | 0,999 (0,044) | 0,993 (0,075) | 0,999 (0,064) | 1,002 (0,041) |
| 4 | 2.103 | 1,011 (0,052) | 1,014 (0,056) | 0,987 (0,038) | 0,996 (0,085) | 0,985 (0,072) | 1,020 (0,068) | 1,002 (0,031) |
| 5 | 8.313 | 1,003 (0,034) | 0,987 (0,054) | 1,006 (0,039) | 0,969 (0,049) | 1,005 (0,054) | 0,986 (0,065) | 1,000 (0,034) |
| 6 | 32.999 | 1,000 (0,054) | 0,995 (0,041) | 0,984 (0,060) | 0,997 (0,038) | 1,001 (0,050) | 0,978 (0,046) | 1,005 (0,030) |
| 7 | 116.082 | 1,008 (0,041) | 1,000 (0,032) | 0,992 (0,045) | 0,999 (0,039) | 1,012 (0,061) | 1,011 (0,071) | 1,015 (0,061) |
| 8 | 217.949 | 0,999 (0,057) | 1,011 (0,041) | 1,011 (0,039) | 0,994 (0,037) | 0,990 (0,042) | 1,001 (0,057) | 1,004 (0,031) |
| 9 | 348.589 | 1,011 (0,051) | 1,002 (0,035) | 0,994 (0,057) | 0,997 (0,041) | 0,994 (0,048) | 0,990 (0,045) | 1,008 (0,045) |
| 10 | 491.358 | 0,992 (0,040) | 0,994 (0,083) | 0,998 (0,039) | 0,989 (0,037) | 0,999 (0,034) | 0,986 (0,037) | 0,994 (0,045) |


### E-6.5g-simplify. A/A: Y do simplify por tamanho (controle contra controle)

**Experimento:** A/A: Y de cada execução.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Cada célula é a média entre as execuções, com o desvio-padrão entre parênteses.

**Origem dos dados:** A/A: `aa_*_isolado.json`, 30 execuções por classe.

**Informações do artigo que esta tabela permite verificar:** no A/A, Y não depende de N

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 1,007 (0,064) | 0,990 (0,049) | 0,990 (0,044) | 1,012 (0,068) | 0,998 (0,057) | 0,990 (0,077) | 0,997 (0,048) |
| 2 | 139 | 0,998 (0,046) | 1,016 (0,050) | 1,005 (0,057) | 1,014 (0,054) | 0,978 (0,051) | 1,011 (0,049) | 1,005 (0,038) |
| 3 | 545 | 0,998 (0,041) | 1,013 (0,062) | 1,010 (0,056) | 1,001 (0,049) | 0,992 (0,055) | 1,007 (0,062) | 1,003 (0,034) |
| 4 | 2.103 | 1,003 (0,063) | 1,002 (0,065) | 0,999 (0,034) | 0,995 (0,098) | 0,997 (0,065) | 1,004 (0,051) | 1,006 (0,034) |
| 5 | 8.313 | 1,004 (0,026) | 0,986 (0,056) | 0,997 (0,040) | 0,978 (0,033) | 1,004 (0,036) | 0,996 (0,060) | 1,008 (0,037) |
| 6 | 32.999 | 0,997 (0,046) | 0,980 (0,045) | 0,993 (0,036) | 0,994 (0,039) | 1,000 (0,036) | 0,996 (0,055) | 1,003 (0,032) |
| 7 | 116.082 | 1,014 (0,040) | 0,993 (0,033) | 0,999 (0,037) | 1,000 (0,027) | 1,013 (0,058) | 1,008 (0,060) | 1,005 (0,047) |
| 8 | 217.949 | 0,996 (0,041) | 1,011 (0,069) | 1,005 (0,032) | 1,003 (0,058) | 0,992 (0,028) | 0,998 (0,040) | 0,993 (0,038) |
| 9 | 348.589 | 1,012 (0,035) | 1,005 (0,037) | 1,004 (0,042) | 1,004 (0,045) | 1,005 (0,049) | 0,999 (0,048) | 1,011 (0,040) |
| 10 | 491.358 | 0,999 (0,027) | 1,000 (0,073) | 1,005 (0,033) | 0,989 (0,026) | 0,995 (0,026) | 0,995 (0,037) | 0,998 (0,043) |


<a id="71"></a>

## Seção 7.1. Corretude

### A3. Matriz de confusão das implementações contra o oráculo (2.217.248 consultas dos quatro tipos de refino)

**Experimento:** Verificação de corretude (experimentos A a D): cada implementação foi comparada, consulta a consulta, com um oráculo.

**Colunas:** **Alvo**: o que se tenta fundir (hexágono ou semi-hexágono de borda). **Oráculo**: o que o oráculo decide (aceita ou recusa). **Classe aceita / recusa**: quantas vezes a implementação aceitou ou recusou.

**Como ler:** A diagonal são os acordos. Fora dela, 'oráculo recusa e classe aceita' é falha de segurança; 'oráculo aceita e classe recusa' é incompletude.

**Origem dos dados:** Corretude A–D, camada GC (geometria e contador): `matriz` de cada execução, somada. Fora da diagonal: falhas de segurança (oráculo recusa, classe aceita) e incompletudes (oráculo aceita, classe recusa).

**Informações do artigo que esta tabela permite verificar:** 2.217.248 consultas; nenhuma falha de segurança nem incompletude

| Alvo | Oráculo | Classe aceita | Classe recusa |
|---|---|---|---|
| Hexágono | aceita | 1.361.275 | 0 |
|  | recusa | 0 | 702.153 |
| Semi de borda | aceita | 94.392 | 0 |
|  | recusa | 0 | 59.428 |


### E-7.1a. Consultas por tipo de refino e classe

**Experimento:** Corretude A a D (fuzz comum, refino parcial, em foco e uniforme).

**Colunas:** **Execuções**: execuções do tipo. **Consultas**: fusões consultadas. **Recusadas pelo oráculo**: consultas em que o oráculo recusa. **Falhas de segurança / Incompletudes / Resultado diferente**: divergências contra o oráculo.

**Como ler:** Todas as colunas de divergência devem ser zero para a implementação concordar com o oráculo.

**Origem dos dados:** Corretude A–D, camada GC; recusadas = consultas com `deveria=0`.

**Informações do artigo que esta tabela permite verificar:** 2.217.248 consultas; nenhum resultado diferente da fusão do oráculo

| Tipo de refino | Classe | Execuções | Consultas | Recusadas pelo oráculo | Falhas de segurança | Incompletudes | Resultado diferente da fusão do oráculo |
|---|---|---|---|---|---|---|---|
| fuzz comum | Dotted | 16 | 95.592 | 25.072 | 0 | 0 | 0 |
| fuzz comum | Slots | 16 | 95.592 | 25.072 | 0 | 0 | 0 |
| fuzz comum | Byte | 16 | 95.592 | 25.072 | 0 | 0 | 0 |
| fuzz comum | IntKey | 16 | 95.592 | 25.072 | 0 | 0 | 0 |
| fuzz comum | FloatKey | 16 | 95.592 | 25.072 | 0 | 0 | 0 |
| fuzz comum | Numba | 16 | 95.592 | 25.072 | 0 | 0 | 0 |
| fuzz comum | Sorted | 16 | 95.592 | 25.072 | 0 | 0 | 0 |
| fuzz comum | todas | 112 | 669.144 | 175.504 | 0 | 0 | 0 |
| refino parcial | Dotted | 6 | 1.834 | 1.101 | 0 | 0 | 0 |
| refino parcial | Slots | 6 | 1.834 | 1.101 | 0 | 0 | 0 |
| refino parcial | Byte | 240 | 80.922 | 37.326 | 0 | 0 | 0 |
| refino parcial | todas | 252 | 84.590 | 39.528 | 0 | 0 | 0 |
| refino em foco | Dotted | 6 | 4.936 | 4.357 | 0 | 0 | 0 |
| refino em foco | Slots | 6 | 4.936 | 4.357 | 0 | 0 | 0 |
| refino em foco | Byte | 360 | 270.834 | 236.334 | 0 | 0 | 0 |
| refino em foco | todas | 372 | 280.706 | 245.048 | 0 | 0 | 0 |
| refino uniforme | Dotted | 18 | 167.942 | 42.041 | 0 | 0 | 0 |
| refino uniforme | Slots | 18 | 167.942 | 42.041 | 0 | 0 | 0 |
| refino uniforme | Byte | 18 | 167.942 | 42.041 | 0 | 0 | 0 |
| refino uniforme | IntKey | 18 | 167.942 | 42.041 | 0 | 0 | 0 |
| refino uniforme | FloatKey | 18 | 167.942 | 42.041 | 0 | 0 | 0 |
| refino uniforme | Numba | 18 | 171.549 | 45.648 | 0 | 0 | 0 |
| refino uniforme | Sorted | 18 | 171.549 | 45.648 | 0 | 0 | 0 |
| refino uniforme | todas | 126 | 1.182.808 | 301.501 | 0 | 0 | 0 |


### E-7.1b. Verificador global, desfazer e fusões que a geometria permite e o contador recusa

**Experimento:** Corretude A a D.

**Colunas:** **Verificações / Violações**: chamadas ao verificador global e violações achadas. **Execuções que voltaram à base**: o desfazer devolveu a malha inicial. **Fusões geometricamente válidas recusadas**: a geometria permitia e a regra/contador recusou (camada G).

**Como ler:** '—' no fuzz comum: esse tipo não tem etapa de desfazer.

**Origem dos dados:** Corretude A–D: `verificacoes_checker`, `violacoes_checker`, `params.retorna_base`; camada G da matriz.

**Informações do artigo que esta tabela permite verificar:** 10.005 verificações sem violação; desfazer devolveu a malha inicial em 750 execuções; 172.223 fusões recusadas pelo contador e pela regra

| Tipo de refino | Verificações do verificador global | Violações | Execuções que voltaram à base | Fusões geometricamente válidas recusadas (camada G) |
|---|---|---|---|---|
| fuzz comum | 8.505 | 0 | — | 1.736 |
| refino parcial | 504 | 0 | 252 de 252 | 3.438 |
| refino em foco | 744 | 0 | 372 de 372 | 114 |
| refino uniforme | 252 | 0 | 126 de 126 | 166.935 |
| Total | 10.005 | 0 |  | 172.223 |


### E-4b

*(já apresentada acima: ver E-4b)*

### E-7.1e. Refino uniforme: consultas, recusadas, refinos e aceitos por classe

**Experimento:** Corretude D (refino uniforme).

**Colunas:** **Consultas / Recusadas / Refinos / Fusões aceitas**: contagens por classe. **Soma das faces finais**: tamanho da malha final somado entre as execuções.

**Como ler:** Classes com a mesma sequência de operações devem ter as mesmas contagens.

**Origem dos dados:** Corretude D (refino uniforme).

**Informações do artigo que esta tabela permite verificar:** Sorted e Numba: 171.549 consultas e 45.648 recusadas; as outras cinco: 167.942 e 42.041; refinos, aceitas e malha final iguais

| Classe | Consultas | Recusadas | Refinos | Fusões aceitas | Soma das faces finais |
|---|---|---|---|---|---|
| Dotted | 167.942 | 42.041 | 125.901 | 125.901 | 144 |
| Slots | 167.942 | 42.041 | 125.901 | 125.901 | 144 |
| Byte | 167.942 | 42.041 | 125.901 | 125.901 | 144 |
| IntKey | 167.942 | 42.041 | 125.901 | 125.901 | 144 |
| FloatKey | 167.942 | 42.041 | 125.901 | 125.901 | 144 |
| Numba | 171.549 | 45.648 | 125.901 | 125.901 | 144 |
| Sorted | 171.549 | 45.648 | 125.901 | 125.901 | 144 |


<a id="72"></a>

## Seção 7.2. Tempo contra tamanho

### A4. Tempo por operação contra o tamanho da malha (E2, tempo padrão)

**Experimento:** E2, tempo padrão.

**Colunas:** Eixos logarítmicos: N (faces) e tempo por operação (µs); uma curva por implementação.

**Como ler:** Curva horizontal = custo constante.

![Tempo por operação contra o tamanho da malha (E2, tempo padrão)](figuras/tempo_vs_N.png)

### A5. Tempo médio (µs) com 43 faces e com 791.714 faces, e razão

**Experimento:** E2 (tempo contra tamanho), tempo padrão.

**Colunas:** **menor N / maior N**: tempo médio por operação (µs) no primeiro e no último estágio. **razão**: maior N sobre menor N.

**Como ler:** Uma razão próxima de 1 indica custo quase independente do tamanho.

**Origem dos dados:** E2, tempo padrão: primeiro e último estágio de E-7.2a/b.

**Informações do artigo que esta tabela permite verificar:** 11,4 a 16,6 vezes; Numba 1,0 µs e Dotted 75,9 µs em ≈792 mil

| Classe | split: menor N | split: maior N | split: razão | simplify: menor N | simplify: maior N | simplify: razão |
|---|---|---|---|---|---|---|
| Dotted | 5,42 | 75,87 | 14,0 | 8,68 | 99,13 | 11,4 |
| Slots | 4,35 | 72,39 | 16,6 | 6,50 | 95,51 | 14,7 |
| Byte | 4,61 | 72,34 | 15,7 | 8,52 | 112,03 | 13,2 |
| IntKey | 3,37 | 4,26 | 1,3 | 6,05 | 6,49 | 1,1 |
| FloatKey | 3,44 | 4,47 | 1,3 | 6,22 | 6,91 | 1,1 |
| Numba | 1,02 | 1,01 | 1,0 | 1,14 | 1,13 | 1,0 |
| Sorted | 11,30 | 15,97 | 1,4 | 20,13 | 27,23 | 1,4 |


### E-7.2a. Tempo do split (µs por operação, tempo padrão = média dos regimes frio e quente)

**Experimento:** E2, tempo padrão do alvo.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Valores em µs por operação. Cada célula é a média entre as execuções, com o desvio-padrão entre parênteses.

**Origem dos dados:** E2: `lotes[].alvo.ns_<op>` do alvo, média dos lotes, convertido para µs; célula = média (dp) entre as 8 execuções.

**Informações do artigo que esta tabela permite verificar:** tempos em µs citados na Seção 7.2 e na Conclusão

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 5,42 (0,39) | 4,35 (0,38) | 4,61 (0,29) | 3,37 (0,15) | 3,44 (0,30) | 1,02 (0,13) | 11,30 (0,45) |
| 2 | 139 | 5,40 (0,23) | 4,66 (0,37) | 4,95 (0,21) | 3,13 (0,20) | 3,20 (0,10) | 0,78 (0,05) | 12,37 (0,65) |
| 3 | 545 | 4,97 (0,37) | 4,21 (0,32) | 4,52 (0,31) | 2,87 (0,11) | 3,13 (0,15) | 0,77 (0,06) | 12,81 (0,66) |
| 4 | 2.103 | 5,32 (0,32) | 4,55 (0,16) | 4,88 (0,22) | 3,11 (0,32) | 3,42 (0,31) | 0,82 (0,06) | 12,85 (0,64) |
| 5 | 8.313 | 6,25 (0,23) | 5,29 (0,28) | 5,65 (0,40) | 2,96 (0,12) | 3,11 (0,17) | 0,83 (0,04) | 12,89 (0,49) |
| 6 | 32.999 | 11,82 (0,52) | 11,23 (0,83) | 12,03 (1,34) | 4,93 (0,21) | 5,02 (0,05) | 0,97 (0,06) | 13,63 (0,99) |
| 7 | 116.082 | 17,33 (1,20) | 15,44 (0,83) | 15,89 (0,66) | 3,89 (0,08) | 4,09 (0,10) | 0,94 (0,04) | 14,35 (0,51) |
| 8 | 217.949 | 24,00 (1,31) | 22,33 (1,51) | 22,92 (0,64) | 4,01 (0,13) | 4,43 (0,34) | 0,95 (0,04) | 15,16 (0,43) |
| 9 | 348.589 | 32,23 (2,17) | 30,06 (1,07) | 30,87 (0,82) | 4,12 (0,07) | 4,45 (0,27) | 1,05 (0,12) | 15,19 (0,78) |
| 10 | 491.358 | 53,18 (4,03) | 48,56 (2,22) | 51,25 (5,93) | 4,39 (0,14) | 4,52 (0,14) | 1,02 (0,05) | 15,75 (0,58) |
| 11 | 639.415 | 94,12 (3,37) | 90,57 (4,21) | 91,58 (4,58) | 4,56 (0,20) | 4,70 (0,18) | 1,09 (0,02) | 15,49 (0,49) |
| 12 | 791.714 | 75,87 (5,49) | 72,39 (3,02) | 72,34 (1,51) | 4,26 (0,12) | 4,47 (0,18) | 1,01 (0,03) | 15,97 (0,96) |


### E-7.2b. Tempo do simplify (µs por operação, tempo padrão = média dos regimes frio e quente)

**Experimento:** E2, tempo padrão do alvo.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Valores em µs por operação. Cada célula é a média entre as execuções, com o desvio-padrão entre parênteses.

**Origem dos dados:** E2: `lotes[].alvo.ns_<op>` do alvo, média dos lotes, convertido para µs; célula = média (dp) entre as 8 execuções.

**Informações do artigo que esta tabela permite verificar:** tempos em µs citados na Seção 7.2 e na Conclusão

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 8,68 (0,62) | 6,50 (0,42) | 8,52 (0,32) | 6,05 (0,36) | 6,22 (0,42) | 1,14 (0,18) | 20,13 (0,75) |
| 2 | 139 | 8,79 (0,43) | 6,85 (0,40) | 9,39 (0,42) | 5,55 (0,31) | 5,72 (0,19) | 0,89 (0,04) | 21,53 (0,71) |
| 3 | 545 | 8,55 (0,56) | 6,63 (0,46) | 8,41 (0,52) | 5,00 (0,18) | 5,50 (0,28) | 0,90 (0,04) | 21,76 (0,59) |
| 4 | 2.103 | 9,12 (0,50) | 7,24 (0,30) | 9,03 (0,40) | 5,20 (0,44) | 5,62 (0,27) | 0,91 (0,05) | 22,14 (0,99) |
| 5 | 8.313 | 10,37 (0,58) | 8,28 (0,28) | 10,17 (0,39) | 4,82 (0,11) | 5,13 (0,23) | 0,98 (0,01) | 22,21 (0,85) |
| 6 | 32.999 | 15,09 (0,98) | 13,79 (1,09) | 16,61 (0,94) | 5,40 (0,16) | 5,70 (0,06) | 1,12 (0,06) | 23,20 (1,79) |
| 7 | 116.082 | 24,17 (1,21) | 21,50 (1,15) | 26,91 (1,45) | 5,76 (0,13) | 6,16 (0,10) | 1,09 (0,06) | 24,69 (0,95) |
| 8 | 217.949 | 33,67 (1,63) | 30,18 (1,37) | 37,44 (1,04) | 6,30 (0,30) | 6,74 (0,39) | 1,09 (0,05) | 26,13 (0,87) |
| 9 | 348.589 | 42,71 (2,27) | 38,80 (1,09) | 47,24 (1,03) | 6,36 (0,20) | 6,81 (0,33) | 1,18 (0,13) | 26,35 (1,68) |
| 10 | 491.358 | 71,42 (4,36) | 65,11 (2,35) | 79,89 (9,58) | 6,79 (0,53) | 6,98 (0,26) | 1,16 (0,06) | 26,75 (1,11) |
| 11 | 639.415 | 133,55 (6,94) | 125,01 (4,57) | 153,66 (8,70) | 6,83 (0,27) | 7,10 (0,39) | 1,23 (0,02) | 26,69 (0,71) |
| 12 | 791.714 | 99,13 (2,81) | 95,51 (4,67) | 112,03 (6,13) | 6,49 (0,40) | 6,91 (0,61) | 1,13 (0,02) | 27,23 (1,31) |


### E-7.2c1-split. split: tempo no estágio sobre o tempo com 43 faces

**Experimento:** Razões das médias de E-7.2a/b.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Tempo no estágio sobre o tempo com 43 faces. Cada célula é um único número, calculado a partir das médias.

**Origem dos dados:** Razão das médias de E-7.2a/b.

**Informações do artigo que esta tabela permite verificar:** crescimento de 11,4 a 16,6 vezes; ×15,7/×13,2 (Byte); IntKey e FloatKey ×1,1–1,3

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 |
| 2 | 139 | 1,00 | 1,07 | 1,07 | 0,93 | 0,93 | 0,77 | 1,09 |
| 3 | 545 | 0,92 | 0,97 | 0,98 | 0,85 | 0,91 | 0,76 | 1,13 |
| 4 | 2.103 | 0,98 | 1,05 | 1,06 | 0,92 | 1,00 | 0,80 | 1,14 |
| 5 | 8.313 | 1,15 | 1,22 | 1,23 | 0,88 | 0,91 | 0,82 | 1,14 |
| 6 | 32.999 | 2,18 | 2,58 | 2,61 | 1,46 | 1,46 | 0,96 | 1,21 |
| 7 | 116.082 | 3,20 | 3,55 | 3,45 | 1,15 | 1,19 | 0,93 | 1,27 |
| 8 | 217.949 | 4,43 | 5,14 | 4,98 | 1,19 | 1,29 | 0,94 | 1,34 |
| 9 | 348.589 | 5,94 | 6,91 | 6,70 | 1,22 | 1,29 | 1,03 | 1,34 |
| 10 | 491.358 | 9,81 | 11,17 | 11,13 | 1,30 | 1,31 | 1,00 | 1,39 |
| 11 | 639.415 | 17,36 | 20,83 | 19,89 | 1,35 | 1,37 | 1,07 | 1,37 |
| 12 | 791.714 | 13,99 | 16,65 | 15,71 | 1,26 | 1,30 | 0,99 | 1,41 |


### E-7.2c1-simplify. simplify: tempo no estágio sobre o tempo com 43 faces

**Experimento:** Razões das médias de E-7.2a/b.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Tempo no estágio sobre o tempo com 43 faces. Cada célula é um único número, calculado a partir das médias.

**Origem dos dados:** Razão das médias de E-7.2a/b.

**Informações do artigo que esta tabela permite verificar:** crescimento de 11,4 a 16,6 vezes; ×15,7/×13,2 (Byte); IntKey e FloatKey ×1,1–1,3

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 |
| 2 | 139 | 1,01 | 1,05 | 1,10 | 0,92 | 0,92 | 0,78 | 1,07 |
| 3 | 545 | 0,99 | 1,02 | 0,99 | 0,83 | 0,88 | 0,79 | 1,08 |
| 4 | 2.103 | 1,05 | 1,11 | 1,06 | 0,86 | 0,90 | 0,80 | 1,10 |
| 5 | 8.313 | 1,19 | 1,27 | 1,19 | 0,80 | 0,83 | 0,86 | 1,10 |
| 6 | 32.999 | 1,74 | 2,12 | 1,95 | 0,89 | 0,92 | 0,98 | 1,15 |
| 7 | 116.082 | 2,79 | 3,31 | 3,16 | 0,95 | 0,99 | 0,96 | 1,23 |
| 8 | 217.949 | 3,88 | 4,64 | 4,40 | 1,04 | 1,08 | 0,95 | 1,30 |
| 9 | 348.589 | 4,92 | 5,97 | 5,55 | 1,05 | 1,09 | 1,03 | 1,31 |
| 10 | 491.358 | 8,23 | 10,01 | 9,38 | 1,12 | 1,12 | 1,02 | 1,33 |
| 11 | 639.415 | 15,39 | 19,22 | 18,04 | 1,13 | 1,14 | 1,08 | 1,33 |
| 12 | 791.714 | 11,42 | 14,69 | 13,15 | 1,07 | 1,11 | 0,99 | 1,35 |


### E-7.2c2-split. split: tempo no estágio sobre o do estágio anterior

**Experimento:** Razões das médias de E-7.2a/b.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Tempo no estágio sobre o do estágio anterior. Cada célula é um único número, calculado a partir das médias.

**Origem dos dados:** Razão das médias de E-7.2a/b entre estágios consecutivos.

**Informações do artigo que esta tabela permite verificar:** entre 8.313 e 32.999: split ×1,89–2,13; simplify ×1,5–1,7

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 2 | 139 | 1,00 | 1,07 | 1,07 | 0,93 | 0,93 | 0,77 | 1,09 |
| 3 | 545 | 0,92 | 0,90 | 0,91 | 0,92 | 0,98 | 0,99 | 1,04 |
| 4 | 2.103 | 1,07 | 1,08 | 1,08 | 1,08 | 1,09 | 1,06 | 1,00 |
| 5 | 8.313 | 1,18 | 1,16 | 1,16 | 0,95 | 0,91 | 1,02 | 1,00 |
| 6 | 32.999 | 1,89 | 2,12 | 2,13 | 1,67 | 1,61 | 1,17 | 1,06 |
| 7 | 116.082 | 1,47 | 1,37 | 1,32 | 0,79 | 0,82 | 0,96 | 1,05 |
| 8 | 217.949 | 1,39 | 1,45 | 1,44 | 1,03 | 1,08 | 1,01 | 1,06 |
| 9 | 348.589 | 1,34 | 1,35 | 1,35 | 1,03 | 1,00 | 1,10 | 1,00 |
| 10 | 491.358 | 1,65 | 1,62 | 1,66 | 1,07 | 1,02 | 0,97 | 1,04 |
| 11 | 639.415 | 1,77 | 1,87 | 1,79 | 1,04 | 1,04 | 1,07 | 0,98 |
| 12 | 791.714 | 0,81 | 0,80 | 0,79 | 0,93 | 0,95 | 0,92 | 1,03 |


### E-7.2c2-simplify. simplify: tempo no estágio sobre o do estágio anterior

**Experimento:** Razões das médias de E-7.2a/b.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Tempo no estágio sobre o do estágio anterior. Cada célula é um único número, calculado a partir das médias.

**Origem dos dados:** Razão das médias de E-7.2a/b entre estágios consecutivos.

**Informações do artigo que esta tabela permite verificar:** entre 8.313 e 32.999: split ×1,89–2,13; simplify ×1,5–1,7

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 2 | 139 | 1,01 | 1,05 | 1,10 | 0,92 | 0,92 | 0,78 | 1,07 |
| 3 | 545 | 0,97 | 0,97 | 0,90 | 0,90 | 0,96 | 1,01 | 1,01 |
| 4 | 2.103 | 1,07 | 1,09 | 1,07 | 1,04 | 1,02 | 1,01 | 1,02 |
| 5 | 8.313 | 1,14 | 1,14 | 1,13 | 0,93 | 0,91 | 1,07 | 1,00 |
| 6 | 32.999 | 1,46 | 1,67 | 1,63 | 1,12 | 1,11 | 1,14 | 1,04 |
| 7 | 116.082 | 1,60 | 1,56 | 1,62 | 1,07 | 1,08 | 0,98 | 1,06 |
| 8 | 217.949 | 1,39 | 1,40 | 1,39 | 1,09 | 1,10 | 0,99 | 1,06 |
| 9 | 348.589 | 1,27 | 1,29 | 1,26 | 1,01 | 1,01 | 1,09 | 1,01 |
| 10 | 491.358 | 1,67 | 1,68 | 1,69 | 1,07 | 1,03 | 0,98 | 1,02 |
| 11 | 639.415 | 1,87 | 1,92 | 1,92 | 1,01 | 1,02 | 1,06 | 1,00 |
| 12 | 791.714 | 0,74 | 0,76 | 0,73 | 0,95 | 0,97 | 0,92 | 1,02 |


### E-7.2d. Máximo do tempo médio ao longo dos estágios

**Experimento:** Máximo das médias de E-7.2a/b.

**Colunas:** **N do máximo**: tamanho do estágio em que o tempo médio é máximo. **µs**: esse tempo.

**Como ler:** Máximo antes do último estágio indica queda do custo no fim.

**Origem dos dados:** Máximo, entre os 12 estágios, das médias de E-7.2a/b.

**Informações do artigo que esta tabela permite verificar:** máximo local do split de IntKey/FloatKey em 32.999 faces; máximo de Dotted/Slots/Byte em ≈639 mil e queda no último

| Classe | split: N do máximo | split: µs | simplify: N do máximo | simplify: µs |
|---|---|---|---|---|
| Dotted | 639.415 | 94,12 | 639.415 | 133,55 |
| Slots | 639.415 | 90,57 | 639.415 | 125,01 |
| Byte | 639.415 | 91,58 | 639.415 | 153,66 |
| IntKey | 32.999 | 4,93 | 639.415 | 6,83 |
| FloatKey | 32.999 | 5,02 | 639.415 | 7,10 |
| Numba | 639.415 | 1,09 | 639.415 | 1,23 |
| Sorted | 791.714 | 15,97 | 791.714 | 27,23 |


### E-7.2e-split. Posto de velocidade no split (1 = mais rápida)

**Experimento:** Ordem das médias de E-7.2a/b.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Cada coluna dá o posto da implementação.

**Como ler:** Posto 1 é a mais rápida.

**Origem dos dados:** Ordem das médias de E-7.2a/b em cada estágio.

**Informações do artigo que esta tabela permite verificar:** Sorted é a mais lenta até 32.999 faces; Numba é a mais rápida; IntKey/FloatKey são as mais rápidas entre as de Python

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 6 | 4 | 5 | 2 | 3 | 1 | 7 |
| 2 | 139 | 6 | 4 | 5 | 2 | 3 | 1 | 7 |
| 3 | 545 | 6 | 4 | 5 | 2 | 3 | 1 | 7 |
| 4 | 2.103 | 6 | 4 | 5 | 2 | 3 | 1 | 7 |
| 5 | 8.313 | 6 | 4 | 5 | 2 | 3 | 1 | 7 |
| 6 | 32.999 | 5 | 4 | 6 | 2 | 3 | 1 | 7 |
| 7 | 116.082 | 7 | 5 | 6 | 2 | 3 | 1 | 4 |
| 8 | 217.949 | 7 | 5 | 6 | 2 | 3 | 1 | 4 |
| 9 | 348.589 | 7 | 5 | 6 | 2 | 3 | 1 | 4 |
| 10 | 491.358 | 7 | 5 | 6 | 2 | 3 | 1 | 4 |
| 11 | 639.415 | 7 | 5 | 6 | 2 | 3 | 1 | 4 |
| 12 | 791.714 | 7 | 6 | 5 | 2 | 3 | 1 | 4 |


### E-7.2e-simplify. Posto de velocidade no simplify (1 = mais rápida)

**Experimento:** Ordem das médias de E-7.2a/b.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Cada coluna dá o posto da implementação.

**Como ler:** Posto 1 é a mais rápida.

**Origem dos dados:** Ordem das médias de E-7.2a/b em cada estágio.

**Informações do artigo que esta tabela permite verificar:** Sorted é a mais lenta até 32.999 faces; Numba é a mais rápida; IntKey/FloatKey são as mais rápidas entre as de Python

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 6 | 4 | 5 | 2 | 3 | 1 | 7 |
| 2 | 139 | 5 | 4 | 6 | 2 | 3 | 1 | 7 |
| 3 | 545 | 6 | 4 | 5 | 2 | 3 | 1 | 7 |
| 4 | 2.103 | 6 | 4 | 5 | 2 | 3 | 1 | 7 |
| 5 | 8.313 | 6 | 4 | 5 | 2 | 3 | 1 | 7 |
| 6 | 32.999 | 5 | 4 | 6 | 2 | 3 | 1 | 7 |
| 7 | 116.082 | 5 | 4 | 7 | 2 | 3 | 1 | 6 |
| 8 | 217.949 | 6 | 5 | 7 | 2 | 3 | 1 | 4 |
| 9 | 348.589 | 6 | 5 | 7 | 2 | 3 | 1 | 4 |
| 10 | 491.358 | 6 | 5 | 7 | 2 | 3 | 1 | 4 |
| 11 | 639.415 | 6 | 5 | 7 | 2 | 3 | 1 | 4 |
| 12 | 791.714 | 6 | 5 | 7 | 2 | 3 | 1 | 4 |


### E-7.2e2. Primeiro tamanho em que cada classe é mais lenta que a Sorted

**Experimento:** Comparação das médias com a Sorted.

**Colunas:** **split / simplify**: primeiro N em que a classe fica mais lenta que a Sorted ('nunca' se isso não ocorre).

**Como ler:** A Sorted é a referência por não usar hash.

**Origem dos dados:** Comparação das médias de E-7.2a/b com a Sorted em cada estágio.

**Informações do artigo que esta tabela permite verificar:** as de chave complexa ultrapassam a Sorted a partir de ≈116 mil (218 mil no simplify de Dotted e Slots)

| Classe | split | simplify |
|---|---|---|
| Dotted | 116.082 | 217.949 |
| Slots | 116.082 | 217.949 |
| Byte | 116.082 | 116.082 |
| IntKey | nunca | nunca |
| FloatKey | nunca | nunca |
| Numba | nunca | nunca |


### E-7.2f-split-frio. Tempo do split, regime frio (µs)

**Experimento:** E2, regimes de cache: frio = primeiro acesso após expulsar a cache; quente = segundo acesso.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Valores em µs. Cada célula é a média entre as execuções, com o desvio-padrão entre parênteses.

**Origem dos dados:** E2: `lotes[].alvo.ns_split_frio`, média dos lotes, em µs.

**Informações do artigo que esta tabela permite verificar:** base da leitura por regime (Seção 7.3.2)

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 5,92 (0,68) | 4,68 (0,46) | 4,89 (0,34) | 3,70 (0,24) | 3,49 (0,11) | 1,32 (0,23) | 11,69 (0,44) |
| 2 | 139 | 5,58 (0,32) | 5,01 (0,73) | 5,11 (0,31) | 3,21 (0,16) | 3,27 (0,16) | 0,87 (0,06) | 12,64 (1,07) |
| 3 | 545 | 5,30 (0,58) | 4,29 (0,39) | 4,73 (0,47) | 3,02 (0,13) | 3,22 (0,14) | 0,90 (0,11) | 13,21 (1,40) |
| 4 | 2.103 | 5,57 (0,47) | 4,76 (0,12) | 5,11 (0,34) | 3,18 (0,13) | 3,74 (0,55) | 0,96 (0,07) | 12,93 (0,64) |
| 5 | 8.313 | 6,71 (0,40) | 5,56 (0,21) | 5,83 (0,25) | 3,05 (0,08) | 3,25 (0,18) | 0,98 (0,05) | 13,27 (0,65) |
| 6 | 32.999 | 12,31 (2,34) | 11,60 (2,72) | 12,51 (2,47) | 5,03 (1,48) | 5,06 (1,36) | 1,25 (0,09) | 14,20 (1,36) |
| 7 | 116.082 | 20,57 (2,20) | 17,52 (1,07) | 18,04 (0,78) | 4,42 (0,14) | 4,60 (0,15) | 1,23 (0,10) | 15,06 (0,64) |
| 8 | 217.949 | 29,11 (2,49) | 26,84 (1,91) | 27,41 (1,14) | 4,59 (0,09) | 5,10 (0,66) | 1,26 (0,06) | 15,89 (0,56) |
| 9 | 348.589 | 38,28 (2,70) | 35,40 (1,28) | 35,68 (0,68) | 4,83 (0,13) | 5,05 (0,15) | 1,41 (0,21) | 15,74 (0,66) |
| 10 | 491.358 | 60,84 (4,12) | 55,78 (2,18) | 59,10 (5,66) | 5,12 (0,20) | 5,21 (0,21) | 1,39 (0,10) | 16,39 (0,85) |
| 11 | 639.415 | 100,82 (5,46) | 95,82 (5,36) | 95,82 (4,51) | 5,21 (0,16) | 5,51 (0,23) | 1,51 (0,04) | 16,40 (0,54) |
| 12 | 791.714 | 83,28 (4,32) | 81,02 (3,68) | 79,39 (2,00) | 5,07 (0,15) | 5,27 (0,29) | 1,39 (0,06) | 16,51 (0,62) |


### E-7.2f-split-quente. Tempo do split, regime quente (µs)

**Experimento:** E2, regimes de cache: frio = primeiro acesso após expulsar a cache; quente = segundo acesso.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Valores em µs. Cada célula é a média entre as execuções, com o desvio-padrão entre parênteses.

**Origem dos dados:** E2: `lotes[].alvo.ns_split_quente`, média dos lotes, em µs.

**Informações do artigo que esta tabela permite verificar:** base da leitura por regime (Seção 7.3.2)

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 4,92 (0,29) | 4,02 (0,36) | 4,32 (0,31) | 3,04 (0,11) | 3,39 (0,62) | 0,72 (0,04) | 10,91 (0,57) |
| 2 | 139 | 5,21 (0,14) | 4,32 (0,20) | 4,79 (0,14) | 3,04 (0,28) | 3,14 (0,18) | 0,68 (0,05) | 12,09 (0,40) |
| 3 | 545 | 4,64 (0,20) | 4,12 (0,38) | 4,30 (0,15) | 2,72 (0,10) | 3,04 (0,23) | 0,65 (0,02) | 12,40 (0,61) |
| 4 | 2.103 | 5,07 (0,38) | 4,34 (0,25) | 4,65 (0,21) | 3,04 (0,54) | 3,11 (0,20) | 0,67 (0,06) | 12,77 (0,77) |
| 5 | 8.313 | 5,79 (0,32) | 5,03 (0,46) | 5,47 (0,65) | 2,87 (0,27) | 2,97 (0,27) | 0,68 (0,05) | 12,52 (0,37) |
| 6 | 32.999 | 11,33 (2,14) | 10,86 (2,27) | 11,56 (2,82) | 4,83 (1,42) | 4,98 (1,38) | 0,70 (0,05) | 13,05 (0,71) |
| 7 | 116.082 | 14,09 (0,87) | 13,36 (0,67) | 13,74 (0,85) | 3,36 (0,06) | 3,59 (0,12) | 0,65 (0,03) | 13,64 (0,48) |
| 8 | 217.949 | 18,90 (0,69) | 17,82 (1,29) | 18,42 (0,61) | 3,42 (0,23) | 3,75 (0,36) | 0,64 (0,02) | 14,43 (0,36) |
| 9 | 348.589 | 26,17 (1,97) | 24,72 (1,25) | 26,05 (1,36) | 3,40 (0,09) | 3,84 (0,49) | 0,68 (0,06) | 14,64 (1,11) |
| 10 | 491.358 | 45,52 (5,25) | 41,33 (2,71) | 43,41 (6,50) | 3,66 (0,13) | 3,84 (0,25) | 0,65 (0,02) | 15,12 (0,79) |
| 11 | 639.415 | 87,42 (4,07) | 85,32 (5,16) | 87,34 (6,37) | 3,91 (0,27) | 3,90 (0,18) | 0,67 (0,01) | 14,58 (0,50) |
| 12 | 791.714 | 68,46 (9,32) | 63,76 (3,06) | 65,30 (2,22) | 3,45 (0,11) | 3,67 (0,23) | 0,62 (0,02) | 15,44 (1,51) |


### E-7.2f-simplify-frio. Tempo do simplify, regime frio (µs)

**Experimento:** E2, regimes de cache: frio = primeiro acesso após expulsar a cache; quente = segundo acesso.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Valores em µs. Cada célula é a média entre as execuções, com o desvio-padrão entre parênteses.

**Origem dos dados:** E2: `lotes[].alvo.ns_simplify_frio`, média dos lotes, em µs.

**Informações do artigo que esta tabela permite verificar:** base da leitura por regime (Seção 7.3.2)

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 9,05 (0,58) | 6,99 (0,69) | 8,97 (0,42) | 6,45 (0,69) | 6,72 (0,87) | 1,44 (0,29) | 21,14 (1,35) |
| 2 | 139 | 8,91 (0,40) | 6,70 (0,36) | 9,52 (0,38) | 5,67 (0,36) | 5,87 (0,34) | 0,99 (0,07) | 21,74 (0,75) |
| 3 | 545 | 8,81 (0,49) | 6,97 (0,64) | 8,51 (0,41) | 5,17 (0,25) | 5,72 (0,47) | 0,97 (0,04) | 21,70 (0,82) |
| 4 | 2.103 | 9,47 (0,78) | 7,64 (0,40) | 9,29 (0,32) | 5,64 (0,79) | 5,96 (0,40) | 1,04 (0,08) | 22,48 (1,03) |
| 5 | 8.313 | 10,90 (0,44) | 8,87 (0,27) | 10,72 (0,66) | 5,17 (0,11) | 5,46 (0,29) | 1,11 (0,02) | 22,60 (0,87) |
| 6 | 32.999 | 15,93 (1,44) | 14,52 (1,02) | 17,45 (0,98) | 5,98 (0,16) | 6,37 (0,11) | 1,34 (0,07) | 23,75 (1,74) |
| 7 | 116.082 | 24,98 (1,43) | 22,63 (0,97) | 28,06 (1,84) | 6,71 (0,13) | 7,12 (0,12) | 1,32 (0,10) | 25,58 (1,10) |
| 8 | 217.949 | 35,15 (1,94) | 31,97 (1,83) | 38,96 (1,31) | 7,42 (0,44) | 7,88 (0,52) | 1,33 (0,05) | 27,26 (0,97) |
| 9 | 348.589 | 44,56 (3,86) | 40,67 (0,97) | 49,46 (1,32) | 7,66 (0,36) | 8,12 (0,59) | 1,47 (0,17) | 27,41 (1,95) |
| 10 | 491.358 | 74,13 (6,86) | 68,27 (2,88) | 83,25 (13,67) | 7,91 (0,38) | 8,26 (0,34) | 1,46 (0,04) | 27,59 (1,28) |
| 11 | 639.415 | 134,80 (6,56) | 129,35 (5,34) | 158,43 (13,40) | 8,12 (0,42) | 8,15 (0,23) | 1,59 (0,03) | 27,24 (0,73) |
| 12 | 791.714 | 101,73 (5,48) | 97,84 (5,45) | 115,46 (8,61) | 7,73 (0,30) | 8,01 (0,30) | 1,45 (0,04) | 28,37 (1,75) |


### E-7.2f-simplify-quente. Tempo do simplify, regime quente (µs)

**Experimento:** E2, regimes de cache: frio = primeiro acesso após expulsar a cache; quente = segundo acesso.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Valores em µs. Cada célula é a média entre as execuções, com o desvio-padrão entre parênteses.

**Origem dos dados:** E2: `lotes[].alvo.ns_simplify_quente`, média dos lotes, em µs.

**Informações do artigo que esta tabela permite verificar:** base da leitura por regime (Seção 7.3.2)

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 8,30 (0,82) | 6,02 (0,35) | 8,06 (0,34) | 5,64 (0,45) | 5,71 (0,19) | 0,84 (0,09) | 19,11 (0,77) |
| 2 | 139 | 8,67 (0,56) | 6,99 (0,74) | 9,25 (0,49) | 5,43 (0,33) | 5,56 (0,17) | 0,79 (0,02) | 21,33 (0,73) |
| 3 | 545 | 8,30 (0,73) | 6,30 (0,44) | 8,32 (0,69) | 4,84 (0,16) | 5,28 (0,18) | 0,83 (0,05) | 21,82 (0,98) |
| 4 | 2.103 | 8,77 (0,62) | 6,83 (0,21) | 8,76 (0,50) | 4,76 (0,15) | 5,28 (0,23) | 0,79 (0,03) | 21,80 (0,98) |
| 5 | 8.313 | 9,83 (0,85) | 7,69 (0,46) | 9,62 (0,44) | 4,47 (0,15) | 4,80 (0,20) | 0,85 (0,02) | 21,82 (0,86) |
| 6 | 32.999 | 14,26 (0,67) | 13,07 (1,21) | 15,78 (0,95) | 4,82 (0,27) | 5,02 (0,06) | 0,89 (0,05) | 22,66 (1,90) |
| 7 | 116.082 | 23,36 (1,93) | 20,37 (1,52) | 25,76 (1,94) | 4,81 (0,16) | 5,19 (0,11) | 0,87 (0,06) | 23,80 (0,90) |
| 8 | 217.949 | 32,18 (1,75) | 28,40 (1,00) | 35,92 (1,24) | 5,18 (0,28) | 5,60 (0,36) | 0,84 (0,04) | 25,00 (0,82) |
| 9 | 348.589 | 40,85 (2,04) | 36,94 (1,49) | 45,02 (1,20) | 5,06 (0,12) | 5,49 (0,18) | 0,89 (0,11) | 25,28 (1,50) |
| 10 | 491.358 | 68,71 (4,01) | 61,94 (2,86) | 76,54 (5,92) | 5,67 (0,78) | 5,70 (0,41) | 0,87 (0,08) | 25,91 (1,67) |
| 11 | 639.415 | 132,30 (10,93) | 120,67 (6,52) | 148,89 (7,59) | 5,55 (0,35) | 6,04 (0,66) | 0,88 (0,02) | 26,14 (1,30) |
| 12 | 791.714 | 96,53 (2,95) | 93,18 (4,26) | 108,61 (7,38) | 5,24 (0,65) | 5,81 (1,15) | 0,82 (0,03) | 26,09 (0,98) |


### E-7.2g-split. Máximo de acessos ao dicionário por chamada de split

**Experimento:** E2 estrutural: contagem de acessos ao dicionário (uma execução por classe).

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Máximo, entre as chamadas medidas, de acessos de uma só chamada.

**Origem dos dados:** E2 estrutural (uma execução por classe): `estrutural.<op>.max`.

**Informações do artigo que esta tabela permite verificar:** máximo por chamada de 16 a 27 (split) e 28 a 42 (simplify)

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 27 | 27 | 22 | 22 | 22 | 22 | 22 |
| 2 | 139 | 27 | 27 | 22 | 22 | 22 | 22 | 22 |
| 3 | 545 | 21 | 21 | 19 | 19 | 19 | 19 | 19 |
| 4 | 2.103 | 19 | 19 | 18 | 18 | 18 | 18 | 17 |
| 5 | 8.313 | 17 | 17 | 17 | 17 | 17 | 17 | 17 |
| 6 | 32.999 | 17 | 17 | 17 | 17 | 17 | 17 | 17 |
| 7 | 116.082 | 25 | 25 | 21 | 21 | 21 | 22 | 22 |
| 8 | 217.949 | 27 | 27 | 22 | 22 | 22 | 20 | 22 |
| 9 | 348.589 | 23 | 23 | 20 | 20 | 20 | 20 | 21 |
| 10 | 491.358 | 25 | 25 | 21 | 21 | 21 | 20 | 21 |
| 11 | 639.415 | 25 | 25 | 21 | 21 | 21 | 21 | 21 |
| 12 | 791.714 | 27 | 27 | 22 | 22 | 22 | 21 | 20 |


### E-7.2g-simplify. Máximo de acessos ao dicionário por chamada de simplify

**Experimento:** E2 estrutural: contagem de acessos ao dicionário (uma execução por classe).

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Máximo, entre as chamadas medidas, de acessos de uma só chamada.

**Origem dos dados:** E2 estrutural (uma execução por classe): `estrutural.<op>.max`.

**Informações do artigo que esta tabela permite verificar:** máximo por chamada de 16 a 27 (split) e 28 a 42 (simplify)

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 28 | 28 | 42 | 42 | 42 | 42 | 42 |
| 2 | 139 | 28 | 28 | 42 | 42 | 42 | 42 | 42 |
| 3 | 545 | 28 | 28 | 39 | 39 | 39 | 39 | 39 |
| 4 | 2.103 | 28 | 28 | 38 | 38 | 38 | 38 | 37 |
| 5 | 8.313 | 28 | 28 | 37 | 37 | 37 | 37 | 37 |
| 6 | 32.999 | 28 | 28 | 37 | 37 | 37 | 37 | 37 |
| 7 | 116.082 | 28 | 28 | 41 | 41 | 41 | 42 | 42 |
| 8 | 217.949 | 28 | 28 | 42 | 42 | 42 | 40 | 42 |
| 9 | 348.589 | 28 | 28 | 40 | 40 | 40 | 40 | 41 |
| 10 | 491.358 | 28 | 28 | 41 | 41 | 41 | 40 | 41 |
| 11 | 639.415 | 28 | 28 | 41 | 41 | 41 | 41 | 41 |
| 12 | 791.714 | 28 | 28 | 42 | 42 | 42 | 41 | 40 |


### E-7.2h1. Posições da tabela do dicionário nas execuções de tempo (negrito: a tabela dobrou neste estágio)

**Experimento:** E2, execuções de tempo.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Posições da tabela do dicionário; negrito = a tabela cresceu em relação ao estágio anterior.

**Origem dos dados:** E2 (execuções de tempo): `estagios[].slots`. Não é o arquivo estrutural: a história de inserções e remoções difere e a tabela dobra em outro estágio.

**Informações do artigo que esta tabela permite verificar:** a tabela dobra em ≈792 mil e dobrou antes (entre ≈218 mil e ≈349 mil)

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey |
|---|---|---|---|---|---|---|
| 1 | 43 | 128 | 128 | 128 | 128 | 128 |
| 2 | 139 | **512** | **512** | **512** | **512** | **512** |
| 3 | 545 | **1.024** | **1.024** | **1.024** | **1.024** | **1.024** |
| 4 | 2.103 | **8.192 *(8 exec.: 8.192×6, 4.096×2)** | **8.192 *(8 exec.: 8.192×6, 4.096×2)** | **8.192 *(8 exec.: 8.192×6, 4.096×2)** | **8.192 *(8 exec.: 8.192×6, 4.096×2)** | **8.192 *(8 exec.: 8.192×6, 4.096×2)** |
| 5 | 8.313 | **16.384** | **16.384** | **16.384** | **16.384** | **16.384** |
| 6 | 32.999 | **65.536** | **65.536** | **65.536** | **65.536** | **65.536** |
| 7 | 116.082 | **262.144** | **262.144** | **262.144** | **262.144** | **262.144** |
| 8 | 217.949 | **524.288** | **524.288** | **524.288** | **524.288** | **524.288** |
| 9 | 348.589 | **1.048.576** | **1.048.576** | **1.048.576** | **1.048.576** | **1.048.576** |
| 10 | 491.358 | 1.048.576 | 1.048.576 | 1.048.576 | 1.048.576 | 1.048.576 |
| 11 | 639.415 | 1.048.576 | 1.048.576 | 1.048.576 | 1.048.576 | 1.048.576 |
| 12 | 791.714 | **2.097.152** | **2.097.152** | **2.097.152** | **2.097.152** | **2.097.152** |

> `*`: as execuções não concordam no estágio (a tabela dobrou em momentos diferentes entre execuções).

### E-7.2h2. Fator de carga da tabela do dicionário (ocupação / posições) nas execuções de tempo

**Experimento:** E2, execuções de tempo.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Fator de carga = faces / posições. Cada célula é a média entre as execuções, com o desvio-padrão entre parênteses.

**Origem dos dados:** E2 (execuções de tempo): `estagios[].carga`, média (dp) entre as 8 execuções.

**Informações do artigo que esta tabela permite verificar:** fator de carga 0,42 → 0,33 (≈218 mil → ≈349 mil) e 0,61 → 0,38 (≈639 mil → ≈792 mil)

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey |
|---|---|---|---|---|---|---|
| 1 | 43 | 0,34 (0,00) | 0,34 (0,00) | 0,34 (0,00) | 0,34 (0,00) | 0,34 (0,00) |
| 2 | 139 | 0,27 (0,00) | 0,27 (0,00) | 0,27 (0,00) | 0,27 (0,00) | 0,27 (0,00) |
| 3 | 545 | 0,53 (0,00) | 0,53 (0,00) | 0,53 (0,00) | 0,53 (0,00) | 0,53 (0,00) |
| 4 | 2.103 | 0,32 (0,12) | 0,32 (0,12) | 0,32 (0,12) | 0,32 (0,12) | 0,32 (0,12) |
| 5 | 8.313 | 0,51 (0,00) | 0,51 (0,00) | 0,51 (0,00) | 0,51 (0,00) | 0,51 (0,00) |
| 6 | 32.999 | 0,50 (0,00) | 0,50 (0,00) | 0,50 (0,00) | 0,50 (0,00) | 0,50 (0,00) |
| 7 | 116.082 | 0,44 (0,00) | 0,44 (0,00) | 0,44 (0,00) | 0,44 (0,00) | 0,44 (0,00) |
| 8 | 217.949 | 0,42 (0,00) | 0,42 (0,00) | 0,42 (0,00) | 0,42 (0,00) | 0,42 (0,00) |
| 9 | 348.589 | 0,33 (0,00) | 0,33 (0,00) | 0,33 (0,00) | 0,33 (0,00) | 0,33 (0,00) |
| 10 | 491.358 | 0,47 (0,00) | 0,47 (0,00) | 0,47 (0,00) | 0,47 (0,00) | 0,47 (0,00) |
| 11 | 639.415 | 0,61 (0,00) | 0,61 (0,00) | 0,61 (0,00) | 0,61 (0,00) | 0,61 (0,00) |
| 12 | 791.714 | 0,38 (0,00) | 0,38 (0,00) | 0,38 (0,00) | 0,38 (0,00) | 0,38 (0,00) |


<a id="73"></a>

## Seção 7.3. Teste de tempo constante

### A6. β por execução, β̄, U e δ (E2)

**Experimento:** E2.

**Colunas:** Cada ponto é o β de uma execução; o traço grande é β̄, o losango é U e a linha tracejada é δ.

**Como ler:** Tolerância atendida quando U fica abaixo da linha.

![β por execução, β̄, U e δ (E2)](figuras/limite_beta.png)

### A7. Teste de tempo constante (tempo padrão, ε = 20%)

**Experimento:** E2, tempo padrão (média dos regimes frio e quente), controle no nível 4, ε = 20%.

**Colunas:** **Classe** e **Operação**: a combinação testada. **β̄**: média, entre as execuções, da inclinação de ln Y contra ln N (Y = tempo do alvo / tempo do controle). Se o custo fosse constante, β seria zero. **U**: limite superior unilateral de 95% para β (distribuição t). **Cresc. (%)**: o maior crescimento do custo, de N̄mín a N̄máx, compatível com U, (N̄máx/N̄mín)^U − 1. **ρ̄**: correlação de postos de Spearman entre Y e N, média das execuções. **p_assoc**: p da ausência de associação, por permutação. **p_tol**: p do teste de que β está abaixo da margem δ, com correção de Holm entre split e simplify. **Leitura**: *constante* (sem associação detectável e dentro da tolerância), *dentro da tolerância* (há associação, mas o limite superior fica abaixo da margem), *não* (não se pode afirmar tolerância).

**Como ler:** Leia linha a linha; a tolerância é a margem δ do teste (Seção 6.4).

**Origem dos dados:** E2 (8 execuções por classe): β_r de ln Y contra ln N em cada execução; β̄ = média; U = limite superior unilateral (t); Cresc. = (N̄máx/N̄mín)^U − 1; ρ̄ = Spearman médio e p_assoc por 10⁵ permutações; p_tol = teste de tolerância, com correção de Holm entre split e simplify.

**Informações do artigo que esta tabela permite verificar:** β̄ 0,254–0,298 (complexa) e 0,021–0,044 (demais); U 0,257–0,302 e 0,027–0,049; crescimento plausível de 30% a 1.846%; ρ̄ 0,63–0,97; p_assoc ≤ 10⁻⁵

| Classe | Operação | β̄ | U | Cresc. (%) | ρ̄ | p_assoc | p_tol | Leitura |
|---|---|---|---|---|---|---|---|---|
| Dotted | split | 0,279 | 0,282 | 1.494 | 0,95 | ≤10⁻⁵ | 1,000 | não |
| Dotted | simplify | 0,254 | 0,257 | 1.149 | 0,96 | ≤10⁻⁵ | 1,000 | não |
| Slots | split | 0,298 | 0,302 | 1.846 | 0,96 | ≤10⁻⁵ | 1,000 | não |
| Slots | simplify | 0,281 | 0,285 | 1.536 | 0,97 | ≤10⁻⁵ | 1,000 | não |
| Byte | split | 0,291 | 0,295 | 1.705 | 0,95 | ≤10⁻⁵ | 1,000 | não |
| Byte | simplify | 0,270 | 0,273 | 1.358 | 0,95 | ≤10⁻⁵ | 1,000 | não |
| IntKey | split | 0,044 | 0,048 | 60 | 0,70 | ≤10⁻⁵ | 1,000 | não |
| IntKey | simplify | 0,023 | 0,027 | 30 | 0,69 | ≤10⁻⁵ | 1,000 | não |
| FloatKey | split | 0,043 | 0,049 | 61 | 0,69 | ≤10⁻⁵ | 1,000 | não |
| FloatKey | simplify | 0,021 | 0,027 | 30 | 0,63 | ≤10⁻⁵ | 1,000 | não |
| Numba | split | 0,031 | 0,036 | 42 | 0,70 | ≤10⁻⁵ | 1,000 | não |
| Numba | simplify | 0,030 | 0,034 | 40 | 0,73 | ≤10⁻⁵ | 1,000 | não |
| Sorted | split | 0,034 | 0,036 | 43 | 0,92 | ≤10⁻⁵ | 1,000 | não |
| Sorted | simplify | 0,032 | 0,033 | 38 | 0,92 | ≤10⁻⁵ | 1,000 | não |


### E-7.3a. β_r em cada execução do E2

**Experimento:** E2, uma inclinação por execução.

**Colunas:** **β_1 … β_8**: inclinação de ln Y contra ln N em cada execução. **β̄ / dp**: média e desvio entre execuções. **U / Cresc. / p_tol**: limite superior, crescimento plausível e p do teste de tolerância (bruto e com Holm).

**Como ler:** β̄ perto de zero e U abaixo de δ sustentam custo constante.

**Origem dos dados:** E2: inclinação de ln Y sobre ln N, uma por execução (`betas`).

**Informações do artigo que esta tabela permite verificar:** dp de β_r entre 0,0022 e 0,0090; β̄ e U por célula

| Classe | Operação | β_1 | β_2 | β_3 | β_4 | β_5 | β_6 | β_7 | β_8 | β̄ | dp | U | Cresc. (%) | p_tol | p_tol (Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Dotted | split | 0,2747 | 0,2807 | 0,2866 | 0,2808 | 0,2794 | 0,2752 | 0,2784 | 0,2802 | 0,2795 | 0,0037 | 0,2820 | 1.494 | 1,000 | 1,000 |
| Dotted | simplify | 0,2507 | 0,2590 | 0,2615 | 0,2544 | 0,2503 | 0,2526 | 0,2500 | 0,2559 | 0,2543 | 0,0042 | 0,2571 | 1.149 | 1,000 | 1,000 |
| Slots | split | 0,3064 | 0,2973 | 0,2851 | 0,2960 | 0,2970 | 0,2934 | 0,3041 | 0,3026 | 0,2977 | 0,0068 | 0,3023 | 1.846 | 1,000 | 1,000 |
| Slots | simplify | 0,2858 | 0,2820 | 0,2745 | 0,2787 | 0,2827 | 0,2719 | 0,2869 | 0,2851 | 0,2809 | 0,0054 | 0,2846 | 1.536 | 1,000 | 1,000 |
| Byte | split | 0,2903 | 0,2957 | 0,2873 | 0,2937 | 0,2837 | 0,2845 | 0,2967 | 0,2964 | 0,2910 | 0,0053 | 0,2946 | 1.705 | 1,000 | 1,000 |
| Byte | simplify | 0,2665 | 0,2710 | 0,2638 | 0,2726 | 0,2648 | 0,2659 | 0,2741 | 0,2775 | 0,2695 | 0,0050 | 0,2729 | 1.358 | 1,000 | 1,000 |
| IntKey | split | 0,0468 | 0,0386 | 0,0410 | 0,0478 | 0,0498 | 0,0508 | 0,0420 | 0,0387 | 0,0444 | 0,0049 | 0,0477 | 60 | 1,000 | 1,000 |
| IntKey | simplify | 0,0248 | 0,0221 | 0,0248 | 0,0198 | 0,0280 | 0,0322 | 0,0146 | 0,0209 | 0,0234 | 0,0054 | 0,0270 | 30 | 0,981 | 1,000 |
| FloatKey | split | 0,0500 | 0,0457 | 0,0420 | 0,0229 | 0,0382 | 0,0491 | 0,0495 | 0,0428 | 0,0425 | 0,0090 | 0,0485 | 61 | 1,000 | 1,000 |
| FloatKey | simplify | 0,0264 | 0,0275 | 0,0196 | 0,0004 | 0,0179 | 0,0239 | 0,0235 | 0,0260 | 0,0206 | 0,0088 | 0,0266 | 30 | 0,737 | 1,000 |
| Numba | split | 0,0370 | 0,0220 | 0,0338 | 0,0211 | 0,0287 | 0,0391 | 0,0358 | 0,0319 | 0,0312 | 0,0068 | 0,0357 | 42 | 0,999 | 1,000 |
| Numba | simplify | 0,0287 | 0,0153 | 0,0319 | 0,0295 | 0,0309 | 0,0269 | 0,0392 | 0,0340 | 0,0295 | 0,0069 | 0,0342 | 40 | 0,999 | 1,000 |
| Sorted | split | 0,0323 | 0,0294 | 0,0327 | 0,0332 | 0,0312 | 0,0363 | 0,0397 | 0,0378 | 0,0341 | 0,0035 | 0,0364 | 43 | 1,000 | 1,000 |
| Sorted | simplify | 0,0275 | 0,0313 | 0,0297 | 0,0325 | 0,0321 | 0,0324 | 0,0343 | 0,0335 | 0,0317 | 0,0022 | 0,0331 | 38 | 1,000 | 1,000 |


### E-7.3b. ρ_r de Spearman em cada execução do E2

**Experimento:** E2, uma correlação por execução.

**Colunas:** **ρ_1 … ρ_8**: Spearman de Y contra N em cada execução. **ρ̄** e seu **IC 95%** por bootstrap. **p_assoc**: p da ausência de associação, por permutação.

**Como ler:** ρ̄ perto de 1 indica Y crescente com N.

**Origem dos dados:** E2: correlação de postos de Y contra N por execução (`A.rhos`); p por permutação.

**Informações do artigo que esta tabela permite verificar:** ρ̄ de 0,63 a 0,97

| Classe | Operação | ρ_1 | ρ_2 | ρ_3 | ρ_4 | ρ_5 | ρ_6 | ρ_7 | ρ_8 | ρ̄ | IC 95% (bootstrap) | p_assoc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Dotted | split | 0,972 | 0,958 | 0,958 | 0,916 | 0,930 | 0,937 | 0,965 | 0,958 | 0,949 | [0,94; 0,96] | ≤10⁻⁵ |
| Dotted | simplify | 0,972 | 0,958 | 0,972 | 0,965 | 0,895 | 0,986 | 0,944 | 0,972 | 0,958 | [0,94; 0,97] | ≤10⁻⁵ |
| Slots | split | 0,986 | 0,902 | 0,937 | 0,972 | 0,916 | 0,993 | 0,972 | 0,986 | 0,958 | [0,94; 0,98] | ≤10⁻⁵ |
| Slots | simplify | 0,972 | 0,972 | 0,958 | 0,965 | 0,972 | 0,993 | 0,972 | 0,993 | 0,975 | [0,97; 0,98] | ≤10⁻⁵ |
| Byte | split | 0,958 | 0,958 | 0,958 | 0,930 | 0,951 | 0,972 | 0,965 | 0,937 | 0,954 | [0,94; 0,96] | ≤10⁻⁵ |
| Byte | simplify | 0,958 | 0,958 | 0,958 | 0,958 | 0,958 | 0,972 | 0,923 | 0,937 | 0,953 | [0,94; 0,96] | ≤10⁻⁵ |
| IntKey | split | 0,699 | 0,580 | 0,727 | 0,699 | 0,720 | 0,727 | 0,741 | 0,720 | 0,702 | [0,66; 0,73] | ≤10⁻⁵ |
| IntKey | simplify | 0,734 | 0,664 | 0,748 | 0,517 | 0,846 | 0,881 | 0,503 | 0,643 | 0,692 | [0,61; 0,78] | ≤10⁻⁵ |
| FloatKey | split | 0,748 | 0,769 | 0,706 | 0,336 | 0,818 | 0,790 | 0,664 | 0,657 | 0,686 | [0,58; 0,76] | ≤10⁻⁵ |
| FloatKey | simplify | 0,783 | 0,797 | 0,692 | 0,049 | 0,636 | 0,692 | 0,748 | 0,664 | 0,633 | [0,46; 0,75] | ≤10⁻⁵ |
| Numba | split | 0,762 | 0,559 | 0,811 | 0,476 | 0,755 | 0,818 | 0,748 | 0,657 | 0,698 | [0,61; 0,77] | ≤10⁻⁵ |
| Numba | simplify | 0,573 | 0,448 | 0,867 | 0,699 | 0,748 | 0,643 | 0,888 | 0,944 | 0,726 | [0,61; 0,83] | ≤10⁻⁵ |
| Sorted | split | 0,930 | 0,853 | 0,930 | 0,923 | 0,951 | 0,888 | 0,930 | 0,965 | 0,921 | [0,90; 0,94] | ≤10⁻⁵ |
| Sorted | simplify | 0,860 | 0,888 | 0,923 | 0,972 | 0,965 | 0,951 | 0,895 | 0,902 | 0,920 | [0,89; 0,95] | ≤10⁻⁵ |


### E-7.3c. Faixas por grupo de implementações

**Experimento:** Resumo de E-7.3a por grupo.

**Colunas:** **Grupo**: chave complexa ou demais. **Mínimo / Máximo**: extremos da quantidade entre as células do grupo.

**Origem dos dados:** Mínimo e máximo das células de E-7.3a em cada grupo.

**Informações do artigo que esta tabela permite verificar:** crescimento plausível 1.149%–1.846% (complexa) e 30%–61% (demais)

| Grupo | Quantidade | Mínimo | Máximo |
|---|---|---|---|
| chave complexa (Dotted, Slots, Byte) | β̄ | 0,254 | 0,298 |
| chave complexa (Dotted, Slots, Byte) | U | 0,257 | 0,302 |
| chave complexa (Dotted, Slots, Byte) | Cresc. (%) | 1.149 | 1.846 |
| demais classes | β̄ | 0,021 | 0,044 |
| demais classes | U | 0,027 | 0,049 |
| demais classes | Cresc. (%) | 30 | 61 |


### E-7.3d. Teste de tempo constante com cache fria

**Experimento:** E2, regime frio.

**Colunas:** **Classe** e **Operação**: a combinação testada. **β̄**: média, entre as execuções, da inclinação de ln Y contra ln N (Y = tempo do alvo / tempo do controle). Se o custo fosse constante, β seria zero. **U**: limite superior unilateral de 95% para β (distribuição t). **Cresc. (%)**: o maior crescimento do custo, de N̄mín a N̄máx, compatível com U, (N̄máx/N̄mín)^U − 1. **ρ̄**: correlação de postos de Spearman entre Y e N, média das execuções. **p_assoc**: p da ausência de associação, por permutação. **p_tol**: p do teste de que β está abaixo da margem δ, com correção de Holm entre split e simplify. **Leitura**: *constante* (sem associação detectável e dentro da tolerância), *dentro da tolerância* (há associação, mas o limite superior fica abaixo da margem), *não* (não se pode afirmar tolerância).

**Como ler:** Mesma análise de A7 com o tempo frio.

**Origem dos dados:** E2: mesma análise de A7 sobre `ns_<op>_frio` (primeiro acesso, cache expulsa).

**Informações do artigo que esta tabela permite verificar:** nenhuma combinação aprova; Cresc. de 45% a 2.069%

| Classe | Operação | β̄ | U | Cresc. (%) | ρ̄ | p_assoc | p_tol | Leitura |
|---|---|---|---|---|---|---|---|---|
| Dotted | split | 0,287 | 0,291 | 1.640 | 0,94 | ≤10⁻⁵ | 1,000 | não |
| Dotted | simplify | 0,253 | 0,259 | 1.175 | 0,96 | ≤10⁻⁵ | 1,000 | não |
| Slots | split | 0,306 | 0,313 | 2.069 | 0,95 | ≤10⁻⁵ | 1,000 | não |
| Slots | simplify | 0,281 | 0,286 | 1.556 | 0,97 | ≤10⁻⁵ | 1,000 | não |
| Byte | split | 0,303 | 0,308 | 1.958 | 0,96 | ≤10⁻⁵ | 1,000 | não |
| Byte | simplify | 0,270 | 0,274 | 1.377 | 0,94 | ≤10⁻⁵ | 1,000 | não |
| IntKey | split | 0,057 | 0,060 | 81 | 0,79 | ≤10⁻⁵ | 1,000 | não |
| IntKey | simplify | 0,042 | 0,046 | 57 | 0,82 | ≤10⁻⁵ | 1,000 | não |
| FloatKey | split | 0,058 | 0,063 | 86 | 0,80 | ≤10⁻⁵ | 1,000 | não |
| FloatKey | simplify | 0,036 | 0,042 | 51 | 0,73 | ≤10⁻⁵ | 1,000 | não |
| Numba | split | 0,052 | 0,059 | 79 | 0,79 | ≤10⁻⁵ | 1,000 | não |
| Numba | simplify | 0,043 | 0,048 | 61 | 0,68 | ≤10⁻⁵ | 1,000 | não |
| Sorted | split | 0,036 | 0,039 | 47 | 0,90 | ≤10⁻⁵ | 1,000 | não |
| Sorted | simplify | 0,035 | 0,038 | 45 | 0,92 | ≤10⁻⁵ | 1,000 | não |


### E-7.3e. Teste de tempo constante com cache quente

**Experimento:** E2, regime quente.

**Colunas:** **Classe** e **Operação**: a combinação testada. **β̄**: média, entre as execuções, da inclinação de ln Y contra ln N (Y = tempo do alvo / tempo do controle). Se o custo fosse constante, β seria zero. **U**: limite superior unilateral de 95% para β (distribuição t). **Cresc. (%)**: o maior crescimento do custo, de N̄mín a N̄máx, compatível com U, (N̄máx/N̄mín)^U − 1. **ρ̄**: correlação de postos de Spearman entre Y e N, média das execuções. **p_assoc**: p da ausência de associação, por permutação. **p_tol**: p do teste de que β está abaixo da margem δ, com correção de Holm entre split e simplify. **Leitura**: *constante* (sem associação detectável e dentro da tolerância), *dentro da tolerância* (há associação, mas o limite superior fica abaixo da margem), *não* (não se pode afirmar tolerância).

**Como ler:** Mesma análise de A7 com o tempo quente.

**Origem dos dados:** E2: mesma análise de A7 sobre `ns_<op>_quente` (segundo acesso).

**Informações do artigo que esta tabela permite verificar:** simplify de IntKey/FloatKey e split de Numba constantes; simplify de Numba dentro da tolerância

| Classe | Operação | β̄ | U | Cresc. (%) | ρ̄ | p_assoc | p_tol | Leitura |
|---|---|---|---|---|---|---|---|---|
| Dotted | split | 0,269 | 0,275 | 1.392 | 0,94 | ≤10⁻⁵ | 1,000 | não |
| Dotted | simplify | 0,255 | 0,259 | 1.174 | 0,94 | ≤10⁻⁵ | 1,000 | não |
| Slots | split | 0,287 | 0,291 | 1.640 | 0,96 | ≤10⁻⁵ | 1,000 | não |
| Slots | simplify | 0,281 | 0,286 | 1.562 | 0,97 | ≤10⁻⁵ | 1,000 | não |
| Byte | split | 0,276 | 0,279 | 1.455 | 0,94 | ≤10⁻⁵ | 1,000 | não |
| Byte | simplify | 0,269 | 0,273 | 1.354 | 0,96 | ≤10⁻⁵ | 1,000 | não |
| IntKey | split | 0,029 | 0,035 | 40 | 0,67 | ≤10⁻⁵ | 0,997 | não |
| IntKey | simplify | 0,000 | 0,006 | 6 | 0,10 | 0,329 | <10⁻³ | constante |
| FloatKey | split | 0,024 | 0,032 | 37 | 0,58 | ≤10⁻⁵ | 0,866 | não |
| FloatKey | simplify | 0,002 | 0,008 | 9 | 0,16 | 0,130 | 0,002 | constante |
| Numba | split | −0,003 | −0,001 | -1 | −0,04 | 0,736 | <10⁻³ | constante |
| Numba | simplify | 0,010 | 0,015 | 16 | 0,48 | <10⁻³ | 0,005 | dentro da tolerância |
| Sorted | split | 0,032 | 0,035 | 41 | 0,89 | ≤10⁻⁵ | 1,000 | não |
| Sorted | simplify | 0,028 | 0,030 | 35 | 0,89 | ≤10⁻⁵ | 1,000 | não |


### E-7.3f. β̄ frio e quente

**Experimento:** Comparação de E-7.3d e E-7.3e.

**Colunas:** **β̄ frio / quente / diferença**.

**Como ler:** Diferença positiva: o custo cresce mais com a cache fria.

**Origem dos dados:** E-7.3d e E-7.3e.

**Informações do artigo que esta tabela permite verificar:** β̄ de 0,253 a 0,306 (complexa); frio maior que quente nas oito combinações restantes

| Classe | Operação | β̄ frio | β̄ quente | frio − quente |
|---|---|---|---|---|
| Dotted | split | 0,287 | 0,269 | 0,018 |
| Dotted | simplify | 0,253 | 0,255 | −0,002 |
| Slots | split | 0,306 | 0,287 | 0,019 |
| Slots | simplify | 0,281 | 0,281 | 0,000 |
| Byte | split | 0,303 | 0,276 | 0,027 |
| Byte | simplify | 0,270 | 0,269 | 0,001 |
| IntKey | split | 0,057 | 0,029 | 0,027 |
| IntKey | simplify | 0,042 | 0,000 | 0,041 |
| FloatKey | split | 0,058 | 0,024 | 0,034 |
| FloatKey | simplify | 0,036 | 0,002 | 0,034 |
| Numba | split | 0,052 | −0,003 | 0,055 |
| Numba | simplify | 0,043 | 0,010 | 0,033 |
| Sorted | split | 0,036 | 0,032 | 0,005 |
| Sorted | simplify | 0,035 | 0,028 | 0,006 |


### E-7.3g-split. split: limite superior de q = Y/Y(43) por estágio (✓ aceito dentro de 1+ε = 1,20, ✗ rejeitado)

**Experimento:** E2, tempo padrão.

**Colunas:** Cada célula é o limite superior (95%) de q = Y/Y(43 faces) no estágio. ✓: aceito dentro de 1+ε; ✗: rejeitado.

**Como ler:** O L* é o último ✓ antes do primeiro ✗ da sequência.

**Origem dos dados:** E2: razão de Y de cada estágio ao de 43 faces; limite superior do bootstrap (95%); sequência de hipóteses de cima para baixo.

**Informações do artigo que esta tabela permite verificar:** L* de cada combinação

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 2 | 139 | 1,07 ✓ | 1,12 ✓ | 1,07 ✓ | 0,94 ✓ | 1,01 ✓ | 0,81 ✓ | 1,08 ✓ |
| 3 | 545 | 0,97 ✓ | 1,00 ✓ | 0,98 ✓ | 0,87 ✓ | 0,95 ✓ | 0,80 ✓ | 1,11 ✓ |
| 4 | 2.103 | 1,04 ✓ | 1,09 ✓ | 1,05 ✓ | 0,93 ✓ | 1,02 ✓ | 0,93 ✓ | 1,17 ✓ |
| 5 | 8.313 | 1,20 ✓ | 1,27 ✗ | 1,28 ✗ | 0,91 ✓ | 0,98 ✓ | 0,95 ✓ | 1,14 ✓ |
| 6 | 32.999 | 2,39 ✗ | 2,64 ✗ | 2,67 ✗ | 1,57 ✗ | 1,53 ✗ | 1,07 ✓ | 1,27 ✗ |
| 7 | 116.082 | 3,29 ✗ | 3,61 ✗ | 3,47 ✗ | 1,22 ✗ | 1,28 ✗ | 1,04 ✓ | 1,29 ✗ |
| 8 | 217.949 | 4,46 ✗ | 5,47 ✗ | 4,78 ✗ | 1,25 ✗ | 1,43 ✗ | 1,09 ✓ | 1,34 ✗ |
| 9 | 348.589 | 5,94 ✗ | 7,02 ✗ | 6,65 ✗ | 1,29 ✗ | 1,40 ✗ | 1,19 ✓ | 1,41 ✗ |
| 10 | 491.358 | 9,69 ✗ | 11,18 ✗ | 10,87 ✗ | 1,36 ✗ | 1,39 ✗ | 1,19 ✓ | 1,48 ✗ |
| 11 | 639.415 | 17,36 ✗ | 21,39 ✗ | 20,06 ✗ | 1,42 ✗ | 1,50 ✗ | 1,26 ✗ | 1,39 ✗ |
| 12 | 791.714 | 14,51 ✗ | 16,80 ✗ | 15,46 ✗ | 1,36 ✗ | 1,41 ✗ | 1,13 ✗ | 1,45 ✗ |


### E-7.3g-simplify. simplify: limite superior de q = Y/Y(43) por estágio (✓ aceito dentro de 1+ε = 1,20, ✗ rejeitado)

**Experimento:** E2, tempo padrão.

**Colunas:** Cada célula é o limite superior (95%) de q = Y/Y(43 faces) no estágio. ✓: aceito dentro de 1+ε; ✗: rejeitado.

**Como ler:** O L* é o último ✓ antes do primeiro ✗ da sequência.

**Origem dos dados:** E2: razão de Y de cada estágio ao de 43 faces; limite superior do bootstrap (95%); sequência de hipóteses de cima para baixo.

**Informações do artigo que esta tabela permite verificar:** L* de cada combinação

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 2 | 139 | 1,07 ✓ | 1,06 ✓ | 1,08 ✓ | 0,94 ✓ | 0,96 ✓ | 0,81 ✓ | 1,06 ✓ |
| 3 | 545 | 1,02 ✓ | 1,04 ✓ | 0,97 ✓ | 0,84 ✓ | 0,91 ✓ | 0,82 ✓ | 1,04 ✓ |
| 4 | 2.103 | 1,07 ✓ | 1,11 ✓ | 1,04 ✓ | 0,87 ✓ | 0,91 ✓ | 0,90 ✓ | 1,12 ✓ |
| 5 | 8.313 | 1,18 ✓ | 1,28 ✗ | 1,21 ✗ | 0,81 ✓ | 0,84 ✓ | 0,97 ✓ | 1,10 ✓ |
| 6 | 32.999 | 1,81 ✗ | 2,14 ✗ | 1,91 ✗ | 0,94 ✓ | 0,93 ✓ | 1,06 ✓ | 1,19 ✓ |
| 7 | 116.082 | 2,82 ✗ | 3,25 ✗ | 3,11 ✗ | 1,00 ✓ | 1,03 ✓ | 1,04 ✓ | 1,23 ✗ |
| 8 | 217.949 | 3,91 ✗ | 4,76 ✗ | 4,21 ✗ | 1,09 ✓ | 1,15 ✓ | 1,07 ✓ | 1,28 ✗ |
| 9 | 348.589 | 4,86 ✗ | 5,83 ✗ | 5,27 ✗ | 1,11 ✓ | 1,14 ✓ | 1,21 ✗ | 1,37 ✗ |
| 10 | 491.358 | 8,16 ✗ | 9,97 ✗ | 9,06 ✗ | 1,19 ✓ | 1,15 ✓ | 1,18 ✗ | 1,39 ✗ |
| 11 | 639.415 | 15,52 ✗ | 19,15 ✗ | 17,73 ✗ | 1,19 ✓ | 1,20 ✗ | 1,24 ✗ | 1,34 ✗ |
| 12 | 791.714 | 11,67 ✗ | 14,66 ✗ | 13,02 ✗ | 1,16 ✓ | 1,21 ✗ | 1,11 ✗ | 1,37 ✗ |


### A9. L* e pontos de mudança de nível (tempo padrão, ε = 20%)

**Experimento:** E2, tempo padrão.

**Colunas:** **L\***: maior tamanho (em faces) até o qual o custo permanece dentro da tolerância em relação ao estágio de 43 faces; '(todos)' = todos os estágios aceitos. **1ª e 2ª mud.**: tamanho do primeiro estágio de cada novo trecho de nível constante de Y; **Salto**: variação do nível médio de Y em relação ao trecho anterior.

**Como ler:** L* diz até onde vale a tolerância; as mudanças mostram onde o custo salta.

**Origem dos dados:** E2: L* pela sequência de hipóteses (referência: 43 faces); pontos de mudança por programação dinâmica (critério de Schwarz); Salto: variação do nível médio de Y em relação ao trecho anterior.

**Informações do artigo que esta tabela permite verificar:** L* de cada combinação; mudanças de nível e saltos

| Classe | Operação | L* | 1ª mud.: faces | Salto | 2ª mud.: faces | Salto |
|---|---|---|---|---|---|---|
| Dotted | split | 8.313 | 32.999 | +235% | 491.061 | +376% |
| Dotted | simplify | 8.313 | 116.063 | +206% | 491.061 | +235% |
| Slots | split | 2.103 | 32.999 | +257% | 491.061 | +316% |
| Slots | simplify | 2.103 | 32.999 | +209% | 491.061 | +311% |
| Byte | split | 2.103 | 32.999 | +256% | 491.061 | +349% |
| Byte | simplify | 2.103 | 32.999 | +160% | 491.061 | +387% |
| IntKey | split | 8.313 | 32.999 | +39% | 491.061 | +8% |
| IntKey | simplify | 791.239 (todos) | 545 | −6% | 217.939 | +26% |
| FloatKey | split | 8.313 | 32.999 | +40% | 638.994 | +8% |
| FloatKey | simplify | 491.061 | 116.063 | +12% | 348.451 | +14% |
| Numba | split | 492.102 | 8.313 | +25% | 348.936 | +17% |
| Numba | simplify | 217.974 | 8.313 | +23% | 348.936 | +15% |
| Sorted | split | 8.313 | 32.999 | +18% | 348.936 | +9% |
| Sorted | simplify | 32.999 | 32.999 | +17% | 348.936 | +10% |


### E-7.3h. L* e primeiro estágio rejeitado

**Experimento:** E-7.3g.

**Colunas:** **L\***: último estágio aceito. **Primeiro tamanho rejeitado**.

**Origem dos dados:** E-7.3g: último estágio aceito e primeiro rejeitado.

**Informações do artigo que esta tabela permite verificar:** L* de 8.313 (Dotted), 2.103 (Slots e Byte) ...

| Classe | Operação | L* (faces) | Primeiro tamanho rejeitado |
|---|---|---|---|
| Dotted | split | 8.313 | 32.999 |
| Dotted | simplify | 8.313 | 32.999 |
| Slots | split | 2.103 | 8.313 |
| Slots | simplify | 2.103 | 8.313 |
| Byte | split | 2.103 | 8.313 |
| Byte | simplify | 2.103 | 8.313 |
| IntKey | split | 8.313 | 32.999 |
| IntKey | simplify | 791.239 (todos) | — |
| FloatKey | split | 8.313 | 32.999 |
| FloatKey | simplify | 491.061 | 638.994 |
| Numba | split | 492.102 | 640.466 |
| Numba | simplify | 217.974 | 348.936 |
| Sorted | split | 8.313 | 32.999 |
| Sorted | simplify | 32.999 | 116.132 |


### E-7.3i. Mudanças de nível e razão entre o último e o primeiro trecho

**Experimento:** E2, tempo padrão: pontos de mudança de nível de Y.

**Colunas:** **Nº de mudanças**. **faces / salto**: tamanho do primeiro estágio de cada novo trecho e variação do nível. **Último/primeiro trecho**: produto dos saltos.

**Origem dos dados:** E2: `mudanca.N_na_mudanca`, `saltos_pct`; razão = (1+salto₁)(1+salto₂).

**Informações do artigo que esta tabela permite verificar:** IntKey simplify 1,19; FloatKey simplify 1,28; saltos +160% a +387% (complexa)

| Classe | Operação | Nº de mudanças | 1ª: faces | 1ª: salto | 2ª: faces | 2ª: salto | Último/primeiro trecho |
|---|---|---|---|---|---|---|---|
| Dotted | split | 2 | 32.999 | +235% | 491.061 | +376% | 15,96 |
| Dotted | simplify | 2 | 116.063 | +206% | 491.061 | +235% | 10,25 |
| Slots | split | 2 | 32.999 | +257% | 491.061 | +316% | 14,84 |
| Slots | simplify | 2 | 32.999 | +209% | 491.061 | +311% | 12,73 |
| Byte | split | 2 | 32.999 | +256% | 491.061 | +349% | 16,02 |
| Byte | simplify | 2 | 32.999 | +160% | 491.061 | +387% | 12,65 |
| IntKey | split | 2 | 32.999 | +39% | 491.061 | +8% | 1,50 |
| IntKey | simplify | 2 | 545 | −6% | 217.939 | +26% | 1,19 |
| FloatKey | split | 2 | 32.999 | +40% | 638.994 | +8% | 1,52 |
| FloatKey | simplify | 2 | 116.063 | +12% | 348.451 | +14% | 1,28 |
| Numba | split | 2 | 8.313 | +25% | 348.936 | +17% | 1,46 |
| Numba | simplify | 2 | 8.313 | +23% | 348.936 | +15% | 1,42 |
| Sorted | split | 2 | 32.999 | +18% | 348.936 | +9% | 1,29 |
| Sorted | simplify | 2 | 32.999 | +17% | 348.936 | +10% | 1,29 |


<a id="74"></a>

## Seção 7.4. Ciclo completo e memória

### E-7.4a. Reversibilidade do ciclo (E1)

**Experimento:** E1: ciclo completo de subida e descida.

**Colunas:** **Execuções**: arquivos do E1 (tempo e memória). **Malha final = inicial**: execuções em que a descida restituiu a malha inicial. **Simplify recusados**: soma de fusões recusadas.

**Origem dos dados:** `meta.ok_final` e `meta.recusados` dos arquivos `e1_*_x*.json` (sem `logdobrado`).

**Informações do artigo que esta tabela permite verificar:** 35 execuções, malha final igual à inicial, nenhum simplify recusado

| Classe | Execuções (tempo + memória) | Malha final = inicial | Simplify recusados |
|---|---|---|---|
| Dotted | 5 | 5 | 0 |
| Slots | 5 | 5 | 0 |
| Byte | 5 | 5 | 0 |
| IntKey | 5 | 5 | 0 |
| FloatKey | 5 | 5 | 0 |
| Numba | 5 | 5 | 0 |
| Sorted | 5 | 5 | 0 |
| Total | 35 | 35 | 0 |


### A10. Memória da malha no maior tamanho e ao fim da descida (MB)

**Experimento:** E1 (ciclo completo: subida e descida), execução de memória.

**Colunas:** **N** e **MB**: faces e megabytes da malha no maior tamanho (fim da subida) e ao fim da descida.

**Como ler:** A memória ao fim da descida mostra o que o interpretador não devolveu.

**Origem dos dados:** E1 memória: `bytes_malha` do último checkpoint da subida e da descida.

**Informações do artigo que esta tabela permite verificar:** 7,62 a 225,52 MB em ≈792 mil; 41,94 MB (dicionário), Numba 16,78, Sorted 0,03 ao fim

| Classe | N no maior tamanho | MB no maior tamanho | N ao fim da descida | MB ao fim da descida |
|---|---|---|---|---|
| Dotted | 791.289 | 225,52 | 8 | 41,94 |
| Slots | 791.289 | 105,25 | 8 | 41,94 |
| Byte | 791.289 | 67,26 | 8 | 41,94 |
| IntKey | 791.289 | 67,26 | 8 | 41,94 |
| FloatKey | 791.289 | 60,93 | 8 | 41,94 |
| Numba | 793.444 | 16,78 | 8 | 16,78 |
| Sorted | 793.444 | 7,62 | 8 | 0,03 |


### A11. Memória total ao longo do ciclo (E1)

**Experimento:** E1 memória.

**Colunas:** Memória da malha (MB) contra N ao longo do ciclo; a descida é tracejada.

![Memória total ao longo do ciclo (E1)](figuras/memoria_total.png)

### E-7.4b1. Memória da malha (MB) no fim de cada estágio, subida do ciclo

**Experimento:** E1, execução de memória.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Megabytes de memória da malha (objetos e contêiner).

**Origem dos dados:** E1 memória (`e1_*_memoria.json`, 1 execução por classe): `bytes_malha` do último checkpoint de cada estágio.

**Informações do artigo que esta tabela permite verificar:** 7,62 MB (Sorted) a 225,52 MB (Dotted) em ≈792 mil; ao fim da descida: 41,94 MB (dicionário), Numba 16,78, Sorted 0,03

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 0,01 | 0,01 | 0,00 | 0,00 | 0,00 | 0,01 | 0,00 |
| 2 | 139 | 0,04 | 0,02 | 0,01 | 0,01 | 0,01 | 0,01 | 0,00 |
| 3 | 545 | 0,14 | 0,06 | 0,04 | 0,04 | 0,03 | 0,01 | 0,01 |
| 4 | 2.103 | 0,56 | 0,24 | 0,14 | 0,14 | 0,12 | 0,03 | 0,02 |
| 5 | 8.313 | 2,22 | 0,96 | 0,56 | 0,56 | 0,49 | 0,13 | 0,08 |
| 6 | 32.999 | 8,97 | 3,95 | 2,37 | 2,37 | 2,10 | 0,52 | 0,32 |
| 7 | 116.082 | 32,16 | 14,52 | 8,96 | 8,95 | 8,03 | 2,10 | 1,11 |
| 8 | 217.949 | 61,13 | 27,95 | 17,47 | 17,47 | 15,72 | 4,19 | 2,10 |
| 9 | 348.589 | 91,38 | 38,38 | 21,64 | 21,64 | 18,85 | 8,39 | 3,37 |
| 10 | 491.358 | 135,01 | 60,30 | 36,70 | 36,70 | 32,77 | 8,39 | 4,75 |
| 11 | 639.415 | 169,38 | 72,15 | 41,44 | 41,44 | 36,32 | 8,39 | 6,19 |
| 12 | 791.714 | 225,52 | 105,25 | 67,26 | 67,26 | 60,93 | 16,78 | 7,62 |


### E-7.4b2. Memória da malha (MB) no fim de cada estágio, descida do ciclo

**Experimento:** E1, execução de memória.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Megabytes de memória da malha (objetos e contêiner).

**Origem dos dados:** E1 memória (`e1_*_memoria.json`, 1 execução por classe): `bytes_malha` do último checkpoint de cada estágio.

**Informações do artigo que esta tabela permite verificar:** 7,62 MB (Sorted) a 225,52 MB (Dotted) em ≈792 mil; ao fim da descida: 41,94 MB (dicionário), Numba 16,78, Sorted 0,03

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 41,94 | 41,94 | 41,94 | 41,94 | 41,94 | 16,78 | 0,03 |
| 2 | 139 | 41,95 | 41,95 | 41,94 | 41,94 | 41,94 | 16,78 | 0,03 |
| 3 | 545 | 41,98 | 41,95 | 41,95 | 41,95 | 41,95 | 16,78 | 0,03 |
| 4 | 2.103 | 42,07 | 41,99 | 41,96 | 41,96 | 41,96 | 16,78 | 0,04 |
| 5 | 8.313 | 42,43 | 42,11 | 42,01 | 42,01 | 41,99 | 16,78 | 0,07 |
| 6 | 32.999 | 43,87 | 42,61 | 42,21 | 42,21 | 42,14 | 16,78 | 0,20 |
| 7 | 116.082 | 49,60 | 44,58 | 43,00 | 43,00 | 42,74 | 16,78 | 0,75 |
| 8 | 217.949 | 68,86 | 51,23 | 45,66 | 45,65 | 44,73 | 16,78 | 2,21 |
| 9 | 348.589 | 92,59 | 59,41 | 48,93 | 48,93 | 47,18 | 16,78 | 4,07 |
| 10 | 491.358 | 122,84 | 69,84 | 53,10 | 53,10 | 50,31 | 16,78 | 7,08 |
| 11 | 639.415 | 155,98 | 81,27 | 57,67 | 57,67 | 53,74 | 16,78 | 7,61 |
| 12 | 791.714 | 190,35 | 93,12 | 62,41 | 62,41 | 57,30 | 16,78 | 7,62 |


### E-7.4c. Memória no pico e ao fim da descida, com a parte do contêiner (tabela do dicionário ou vetor)

**Experimento:** E1, execução de memória.

**Colunas:** **Contêiner**: tamanho do dicionário (ou vetor), sem chaves nem valores. **Objetos**: total − contêiner. **B/face**: total / N.

**Como ler:** Contêiner igual ao do pico = a memória da tabela não foi devolvida na descida.

**Origem dos dados:** E1 memória: `bytes_malha`, `getsizeof_F` (contêiner: tamanho do dict ou do vetor; não inclui chaves e valores) e `N`.

**Informações do artigo que esta tabela permite verificar:** tabela e objetos separados; memória final depende do pico em seis das sete; FloatKey ocupa 6,3 MB (≈9%) a menos que IntKey

| Classe | N no pico | Total no pico (MB) | Contêiner no pico (MB) | Objetos no pico (MB) | B/face no pico | Total ao fim (MB) | Contêiner ao fim (MB) | Contêiner igual ao do pico? |
|---|---|---|---|---|---|---|---|---|
| Dotted | 791.289 | 225,52 | 41,94 | 183,58 | 285,0 | 41,94 | 41,94 | sim |
| Slots | 791.289 | 105,25 | 41,94 | 63,30 | 133,0 | 41,94 | 41,94 | sim |
| Byte | 791.289 | 67,26 | 41,94 | 25,32 | 85,0 | 41,94 | 41,94 | sim |
| IntKey | 791.289 | 67,26 | 41,94 | 25,32 | 85,0 | 41,94 | 41,94 | sim |
| FloatKey | 791.289 | 60,93 | 41,94 | 18,99 | 77,0 | 41,94 | 41,94 | sim |
| Numba | 793.444 | 16,78 | 16,78 | -0,00 | 21,1 | 16,78 | 16,78 | sim |
| Sorted | 793.444 | 7,62 | 7,62 | -0,00 | 9,6 | 0,03 | 0,03 | não |


<a id="75"></a>

## Seção 7.5. Custo do simplify e da regra de rede

### A12. Razões por tamanho (E3, E1, E2)

**Experimento:** E3, E1 e E2.

**Colunas:** Três painéis: simplify/split, descida/frio e sem/com Λ, por N.

**Como ler:** 1 = custos iguais.

![Razões por tamanho (E3, E1, E2)](figuras/razoes_vs_N.png)

### A13. Razões com o menor e o maior tamanho

**Experimento:** E3 (simplify/split e sem/com Λ), E1 e E2 (descida/frio).

**Colunas:** **simplify/split**: tempo do simplify sobre o do split, mesma malha. **descida/frio**: simplify da descida do ciclo sobre o simplify a frio do E2. **sem/com Λ**: simplify com a regra de rede trocada por um predicado verdadeiro, sobre o simplify normal.

**Como ler:** Cada razão é um quociente de médias; 1 = custos iguais.

**Origem dos dados:** E3 (simplify/split e sem/com Λ) e E1 sobre E2 (descida/frio) no primeiro e no último estágio de E-7.5a–c.

**Informações do artigo que esta tabela permite verificar:** 1,05 (Numba) a 1,85 (Byte) com 43 faces; 1,03 a 1,70 com ≈792 mil

| Classe | simplify/split: menor N | simplify/split: maior N | descida/frio: menor N | descida/frio: maior N | sem/com Λ: menor N | sem/com Λ: maior N |
|---|---|---|---|---|---|---|
| Dotted | 1,59 | 1,22 | 1,26 | 1,02 | 0,93 | 0,97 |
| Slots | 1,51 | 1,20 | 1,24 | 1,05 | 0,92 | 0,99 |
| Byte | 1,85 | 1,40 | 1,25 | 1,00 | 0,94 | 0,99 |
| IntKey | 1,73 | 1,48 | 1,20 | 1,05 | 0,94 | 0,96 |
| FloatKey | 1,77 | 1,50 | 1,30 | 1,06 | 0,98 | 0,94 |
| Numba | 1,05 | 1,03 | 2,14 | 1,04 | 0,93 | 0,99 |
| Sorted | 1,74 | 1,70 | 0,99 | 1,04 | 1,00 | 0,96 |


### E-7.5a. Razão simplify/split (E3, regime normal)

**Experimento:** E3.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Simplify sobre split no mesmo estágio. Cada célula é um único número, calculado a partir das médias.

**Origem dos dados:** E3: `lotes[].normal.ns_simplify` / `ns_split`, média dos lotes, média entre as 4 execuções.

**Informações do artigo que esta tabela permite verificar:** razão entre 1,02 e 1,91; no nível de ≈639 mil: 1,04; 1,02; 1,22; 1,14; 1,25

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 1,59 | 1,51 | 1,85 | 1,73 | 1,77 | 1,05 | 1,74 |
| 2 | 139 | 1,56 | 1,50 | 1,91 | 1,78 | 1,82 | 1,15 | 1,78 |
| 3 | 545 | 1,70 | 1,57 | 1,87 | 1,77 | 1,81 | 1,13 | 1,72 |
| 4 | 2.103 | 1,74 | 1,64 | 1,89 | 1,74 | 1,77 | 1,11 | 1,73 |
| 5 | 8.313 | 1,72 | 1,57 | 1,87 | 1,64 | 1,71 | 1,15 | 1,74 |
| 6 | 32.999 | 1,53 | 1,51 | 1,72 | 1,47 | 1,53 | 1,14 | 1,73 |
| 7 | 116.082 | 1,21 | 1,18 | 1,48 | 1,45 | 1,47 | 1,11 | 1,73 |
| 8 | 217.949 | 1,20 | 1,18 | 1,46 | 1,49 | 1,55 | 1,09 | 1,72 |
| 9 | 348.589 | 1,16 | 1,14 | 1,34 | 1,50 | 1,52 | 1,08 | 1,71 |
| 10 | 491.358 | 1,21 | 1,16 | 1,38 | 1,46 | 1,50 | 1,10 | 1,72 |
| 11 | 639.415 | 1,04 | 1,02 | 1,22 | 1,15 | 1,25 | 1,11 | 1,72 |
| 12 | 791.714 | 1,22 | 1,20 | 1,40 | 1,48 | 1,50 | 1,03 | 1,70 |


### E-7.5b. Razão descida/frio: simplify da descida (E1) sobre o simplify a frio (E2)

**Experimento:** E1 (descida) sobre E2 (simplify a frio).

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Compara o simplify na descida do ciclo com o simplify isolado a frio.

**Origem dos dados:** E1: `descida[].lotes_ns` (ns/op) ÷ E2: `lotes[].alvo.ns_simplify_frio`; médias entre execuções.

**Informações do artigo que esta tabela permite verificar:** 1,00–1,06 em ≈792 mil; 0,99–1,30 em 43 (Numba 2,14); 0,55–0,62 em ≈639 mil (complexa)

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 1,26 | 1,24 | 1,25 | 1,20 | 1,30 | 2,14 | 0,99 |
| 2 | 139 | 1,20 | 1,19 | 1,13 | 1,02 | 1,00 | 1,52 | 0,77 |
| 3 | 545 | 1,20 | 1,12 | 1,31 | 1,23 | 1,14 | 1,50 | 0,99 |
| 4 | 2.103 | 1,21 | 1,11 | 1,30 | 1,31 | 1,19 | 1,34 | 0,99 |
| 5 | 8.313 | 1,25 | 1,16 | 1,32 | 1,40 | 1,37 | 1,24 | 1,07 |
| 6 | 32.999 | 1,21 | 1,09 | 1,18 | 1,27 | 1,23 | 1,06 | 1,10 |
| 7 | 116.082 | 1,22 | 1,20 | 1,15 | 1,14 | 1,09 | 1,07 | 1,07 |
| 8 | 217.949 | 1,02 | 1,03 | 0,95 | 1,04 | 1,01 | 1,06 | 1,06 |
| 9 | 348.589 | 1,09 | 1,13 | 1,01 | 1,01 | 0,99 | 0,96 | 1,07 |
| 10 | 491.358 | 0,86 | 0,89 | 0,78 | 1,00 | 0,99 | 0,99 | 1,06 |
| 11 | 639.415 | 0,60 | 0,62 | 0,55 | 0,98 | 1,01 | 0,91 | 1,06 |
| 12 | 791.714 | 1,02 | 1,05 | 1,00 | 1,05 | 1,06 | 1,04 | 1,04 |


### E-7.5c. Razão sem/com a regra de rede Λ (simplify, E3)

**Experimento:** E3, ablação da regra de rede.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação. Últimas linhas: média dos estágios e custo médio da regra.

**Como ler:** Razão abaixo de 1: sem a regra o simplify é mais rápido.

**Origem dos dados:** E3: `lotes[].abl.ns_simplify` ÷ `lotes[].normal.ns_simplify`.

**Informações do artigo que esta tabela permite verificar:** 0,88 a 1,03; média dos 12 estágios de 0,937 a 0,988; custo de 1,2% a 6,3%

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 0,93 | 0,92 | 0,94 | 0,94 | 0,98 | 0,93 | 1,00 |
| 2 | 139 | 0,95 | 0,91 | 0,94 | 0,97 | 0,95 | 0,96 | 0,99 |
| 3 | 545 | 0,96 | 0,93 | 0,94 | 0,97 | 0,93 | 1,01 | 0,98 |
| 4 | 2.103 | 0,94 | 0,96 | 0,97 | 0,97 | 0,90 | 0,96 | 0,96 |
| 5 | 8.313 | 0,96 | 0,95 | 0,97 | 0,95 | 0,98 | 1,02 | 0,98 |
| 6 | 32.999 | 0,95 | 0,97 | 0,99 | 0,97 | 0,94 | 0,97 | 0,98 |
| 7 | 116.082 | 1,00 | 0,99 | 0,99 | 1,00 | 0,94 | 0,96 | 0,99 |
| 8 | 217.949 | 0,97 | 0,98 | 0,97 | 0,99 | 0,97 | 1,03 | 0,99 |
| 9 | 348.589 | 0,98 | 0,98 | 0,99 | 0,97 | 0,88 | 1,01 | 0,99 |
| 10 | 491.358 | 0,96 | 0,97 | 0,97 | 0,98 | 0,94 | 1,02 | 0,98 |
| 11 | 639.415 | 0,99 | 1,00 | 0,99 | 0,98 | 0,89 | 0,99 | 0,98 |
| 12 | 791.714 | 0,97 | 0,99 | 0,99 | 0,96 | 0,94 | 0,99 | 0,96 |
|  | média dos estágios | 0,963 | 0,962 | 0,970 | 0,971 | 0,937 | 0,988 | 0,981 |
|  | custo médio (% do tempo do simplify com a regra) | 3,7 | 3,8 | 3,0 | 2,9 | 6,3 | 1,2 | 1,9 |


### E-7.5d1. Razão frio/normal do simplify medida no E3

**Experimento:** E3.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Simplify a frio sobre o normal, medido no E3.

**Origem dos dados:** E3: `lotes[].fria.ns_simplify` ÷ `normal.ns_simplify`.

**Informações do artigo que esta tabela permite verificar:** validação cruzada E3 × E2

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 1,03 | 1,03 | 1,07 | 0,97 | 1,00 | 1,20 | 1,08 |
| 2 | 139 | 0,99 | 0,95 | 0,96 | 0,99 | 0,99 | 1,01 | 0,97 |
| 3 | 545 | 1,04 | 1,03 | 0,98 | 0,99 | 0,97 | 1,05 | 0,97 |
| 4 | 2.103 | 1,05 | 1,00 | 0,99 | 1,07 | 0,98 | 1,07 | 0,97 |
| 5 | 8.313 | 1,05 | 1,05 | 1,02 | 1,05 | 1,03 | 1,22 | 0,99 |
| 6 | 32.999 | 1,06 | 1,11 | 1,06 | 1,09 | 1,07 | 1,17 | 0,99 |
| 7 | 116.082 | 1,04 | 1,02 | 1,06 | 1,18 | 1,12 | 1,20 | 0,99 |
| 8 | 217.949 | 1,01 | 1,01 | 0,98 | 1,17 | 1,17 | 1,22 | 1,06 |
| 9 | 348.589 | 1,02 | 1,01 | 1,04 | 1,17 | 1,10 | 1,32 | 1,05 |
| 10 | 491.358 | 0,99 | 1,01 | 1,05 | 1,16 | 1,14 | 1,25 | 0,99 |
| 11 | 639.415 | 0,95 | 0,95 | 0,97 | 1,16 | 1,08 | 1,29 | 1,02 |
| 12 | 791.714 | 0,99 | 1,06 | 1,02 | 1,18 | 1,18 | 1,31 | 1,00 |


### E-7.5d2. Razão frio/padrão do simplify medida no E2

**Experimento:** E2.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Simplify a frio sobre o padrão, medido no E2.

**Origem dos dados:** E2: `ns_simplify_frio` ÷ tempo padrão.

**Informações do artigo que esta tabela permite verificar:** a razão frio/normal difere em no máximo 0,09 entre E3 e E2 com 43 e ≈792 mil faces

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 1,04 | 1,08 | 1,05 | 1,07 | 1,08 | 1,26 | 1,05 |
| 2 | 139 | 1,01 | 0,98 | 1,01 | 1,02 | 1,03 | 1,11 | 1,01 |
| 3 | 545 | 1,03 | 1,05 | 1,01 | 1,03 | 1,04 | 1,08 | 1,00 |
| 4 | 2.103 | 1,04 | 1,06 | 1,03 | 1,09 | 1,06 | 1,14 | 1,02 |
| 5 | 8.313 | 1,05 | 1,07 | 1,05 | 1,07 | 1,06 | 1,13 | 1,02 |
| 6 | 32.999 | 1,06 | 1,05 | 1,05 | 1,11 | 1,12 | 1,20 | 1,02 |
| 7 | 116.082 | 1,03 | 1,05 | 1,04 | 1,17 | 1,16 | 1,21 | 1,04 |
| 8 | 217.949 | 1,04 | 1,06 | 1,04 | 1,18 | 1,17 | 1,23 | 1,04 |
| 9 | 348.589 | 1,04 | 1,05 | 1,05 | 1,20 | 1,19 | 1,24 | 1,04 |
| 10 | 491.358 | 1,04 | 1,05 | 1,04 | 1,17 | 1,18 | 1,25 | 1,03 |
| 11 | 639.415 | 1,01 | 1,03 | 1,03 | 1,19 | 1,15 | 1,29 | 1,02 |
| 12 | 791.714 | 1,03 | 1,02 | 1,03 | 1,19 | 1,16 | 1,28 | 1,04 |


### E-7.5d3. Diferença absoluta entre as duas razões frio/normal

**Experimento:** Comparação de E-7.5d1 e E-7.5d2.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Diferença absoluta entre as duas medidas independentes.

**Origem dos dados:** |E-7.5d1 − E-7.5d2|.

**Informações do artigo que esta tabela permite verificar:** diferença ≤ 0,09 com 43 e ≈792 mil faces

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 0,012 | 0,044 | 0,019 | 0,094 | 0,077 | 0,066 | 0,028 |
| 2 | 139 | 0,026 | 0,024 | 0,057 | 0,028 | 0,037 | 0,101 | 0,037 |
| 3 | 545 | 0,011 | 0,024 | 0,033 | 0,043 | 0,071 | 0,029 | 0,026 |
| 4 | 2.103 | 0,013 | 0,052 | 0,037 | 0,019 | 0,085 | 0,067 | 0,049 |
| 5 | 8.313 | 0,000 | 0,018 | 0,033 | 0,027 | 0,031 | 0,089 | 0,023 |
| 6 | 32.999 | 0,001 | 0,053 | 0,007 | 0,014 | 0,049 | 0,031 | 0,032 |
| 7 | 116.082 | 0,002 | 0,029 | 0,019 | 0,015 | 0,032 | 0,005 | 0,048 |
| 8 | 217.949 | 0,035 | 0,045 | 0,062 | 0,004 | 0,001 | 0,002 | 0,022 |
| 9 | 348.589 | 0,027 | 0,036 | 0,011 | 0,033 | 0,096 | 0,078 | 0,015 |
| 10 | 491.358 | 0,046 | 0,037 | 0,010 | 0,002 | 0,042 | 0,003 | 0,041 |
| 11 | 639.415 | 0,058 | 0,080 | 0,063 | 0,031 | 0,066 | 0,003 | 0,005 |
| 12 | 791.714 | 0,037 | 0,038 | 0,006 | 0,008 | 0,021 | 0,037 | 0,046 |


<a id="76"></a>

## Seção 7.6. Por que as implementações diferem

### E-7.6a-split. Acessos médios ao dicionário por chamada de split (E3)

**Experimento:** E3 estrutural.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Acessos médios ao dicionário por chamada.

**Origem dos dados:** E3: `estrutural.<op>.media`.

**Informações do artigo que esta tabela permite verificar:** 15,0–19,3 por split; 25,8–38,2 por simplify; Dotted/Slots 25,8–28,0 contra 36,0–38,2

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 19,2 | 19,2 | 18,1 | 18,1 | 18,1 | 18,1 | 18,1 |
| 2 | 139 | 19,3 | 19,3 | 18,2 | 18,2 | 18,2 | 18,2 | 18,2 |
| 3 | 545 | 16,1 | 16,1 | 16,6 | 16,6 | 16,6 | 16,6 | 16,6 |
| 4 | 2.103 | 15,3 | 15,3 | 16,1 | 16,1 | 16,1 | 16,2 | 16,2 |
| 5 | 8.313 | 15,1 | 15,1 | 16,0 | 16,0 | 16,0 | 16,0 | 16,0 |
| 6 | 32.999 | 15,0 | 15,0 | 16,0 | 16,0 | 16,0 | 16,0 | 16,0 |
| 7 | 116.082 | 16,7 | 16,7 | 16,8 | 16,8 | 16,8 | 16,7 | 16,7 |
| 8 | 217.949 | 16,4 | 16,4 | 16,7 | 16,7 | 16,7 | 16,7 | 16,7 |
| 9 | 348.589 | 16,7 | 16,7 | 16,8 | 16,8 | 16,8 | 16,9 | 16,9 |
| 10 | 491.358 | 16,7 | 16,7 | 16,9 | 16,9 | 16,9 | 16,7 | 16,7 |
| 11 | 639.415 | 16,4 | 16,4 | 16,7 | 16,7 | 16,7 | 16,7 | 16,7 |
| 12 | 791.714 | 16,6 | 16,6 | 16,8 | 16,8 | 16,8 | 16,8 | 16,8 |


### E-7.6a-simplify. Acessos médios ao dicionário por chamada de simplify (E3)

**Experimento:** E3 estrutural.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Acessos médios ao dicionário por chamada.

**Origem dos dados:** E3: `estrutural.<op>.media`.

**Informações do artigo que esta tabela permite verificar:** 15,0–19,3 por split; 25,8–38,2 por simplify; Dotted/Slots 25,8–28,0 contra 36,0–38,2

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 25,9 | 25,9 | 38,1 | 38,1 | 38,1 | 38,1 | 38,1 |
| 2 | 139 | 25,8 | 25,8 | 38,2 | 38,2 | 38,2 | 38,2 | 38,2 |
| 3 | 545 | 27,4 | 27,4 | 36,6 | 36,6 | 36,6 | 36,6 | 36,6 |
| 4 | 2.103 | 27,9 | 27,9 | 36,1 | 36,1 | 36,1 | 36,2 | 36,2 |
| 5 | 8.313 | 28,0 | 28,0 | 36,0 | 36,0 | 36,0 | 36,0 | 36,0 |
| 6 | 32.999 | 28,0 | 28,0 | 36,0 | 36,0 | 36,0 | 36,0 | 36,0 |
| 7 | 116.082 | 27,2 | 27,2 | 36,8 | 36,8 | 36,8 | 36,7 | 36,7 |
| 8 | 217.949 | 27,3 | 27,3 | 36,7 | 36,7 | 36,7 | 36,7 | 36,7 |
| 9 | 348.589 | 27,2 | 27,2 | 36,8 | 36,8 | 36,8 | 36,9 | 36,9 |
| 10 | 491.358 | 27,1 | 27,1 | 36,9 | 36,9 | 36,9 | 36,7 | 36,7 |
| 11 | 639.415 | 27,3 | 27,3 | 36,7 | 36,7 | 36,7 | 36,7 | 36,7 |
| 12 | 791.714 | 27,2 | 27,2 | 36,8 | 36,8 | 36,8 | 36,8 | 36,8 |


### E-7.6a-razao. Razão de acessos simplify/split (E3)

**Experimento:** E3 estrutural.

**Colunas:** **Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). Uma coluna por implementação.

**Como ler:** Acessos médios ao dicionário por chamada.

**Origem dos dados:** E-7.6a simplify ÷ split.

**Informações do artigo que esta tabela permite verificar:** razão de acessos 1,34–1,86 contra 2,10–2,25 (Numba)

| Estágio | N | Dotted | Slots | Byte | IntKey | FloatKey | Numba | Sorted |
|---|---|---|---|---|---|---|---|---|
| 1 | 43 | 1,35 | 1,35 | 2,11 | 2,11 | 2,11 | 2,11 | 2,11 |
| 2 | 139 | 1,34 | 1,34 | 2,10 | 2,10 | 2,10 | 2,10 | 2,10 |
| 3 | 545 | 1,70 | 1,70 | 2,21 | 2,21 | 2,21 | 2,21 | 2,21 |
| 4 | 2.103 | 1,83 | 1,83 | 2,24 | 2,24 | 2,24 | 2,24 | 2,24 |
| 5 | 8.313 | 1,86 | 1,86 | 2,25 | 2,25 | 2,25 | 2,25 | 2,25 |
| 6 | 32.999 | 1,86 | 1,86 | 2,25 | 2,25 | 2,25 | 2,25 | 2,25 |
| 7 | 116.082 | 1,63 | 1,63 | 2,19 | 2,19 | 2,19 | 2,20 | 2,20 |
| 8 | 217.949 | 1,67 | 1,67 | 2,20 | 2,20 | 2,20 | 2,20 | 2,20 |
| 9 | 348.589 | 1,63 | 1,63 | 2,19 | 2,19 | 2,19 | 2,19 | 2,19 |
| 10 | 491.358 | 1,62 | 1,62 | 2,19 | 2,19 | 2,19 | 2,19 | 2,19 |
| 11 | 639.415 | 1,67 | 1,67 | 2,20 | 2,20 | 2,20 | 2,20 | 2,20 |
| 12 | 791.714 | 1,64 | 1,64 | 2,19 | 2,19 | 2,19 | 2,19 | 2,19 |


### E-7.6b-split. Razões de tempo entre classes no split

**Experimento:** Razões das médias de E-7.2a/b.

**Colunas:** Cada coluna é o quociente de duas classes; a última linha é a média dos estágios.

**Origem dos dados:** Razões das médias de E-7.2a/b.

**Informações do artigo que esta tabela permite verificar:** Numba 3,3–5,1× (split) e 4,8–6,2× (simplify) mais rápida que IntKey; FloatKey mais lenta que IntKey em média 5% e 6%; Sorted ×1,4

| Estágio | N | Byte/IntKey | FloatKey/IntKey | IntKey/Numba | Sorted/IntKey |
|---|---|---|---|---|---|
| 1 | 43 | 1,37 | 1,02 | 3,32 | 3,35 |
| 2 | 139 | 1,58 | 1,02 | 4,02 | 3,96 |
| 3 | 545 | 1,57 | 1,09 | 3,72 | 4,46 |
| 4 | 2.103 | 1,57 | 1,10 | 3,81 | 4,13 |
| 5 | 8.313 | 1,91 | 1,05 | 3,57 | 4,36 |
| 6 | 32.999 | 2,44 | 1,02 | 5,06 | 2,76 |
| 7 | 116.082 | 4,08 | 1,05 | 4,14 | 3,69 |
| 8 | 217.949 | 5,72 | 1,11 | 4,21 | 3,78 |
| 9 | 348.589 | 7,50 | 1,08 | 3,93 | 3,69 |
| 10 | 491.358 | 11,67 | 1,03 | 4,30 | 3,59 |
| 11 | 639.415 | 20,07 | 1,03 | 4,19 | 3,39 |
| 12 | 791.714 | 16,97 | 1,05 | 4,24 | 3,75 |
|  | média | 6,37 | 1,05 | 4,04 | 3,74 |


### E-7.6b-simplify. Razões de tempo entre classes no simplify

**Experimento:** Razões das médias de E-7.2a/b.

**Colunas:** Cada coluna é o quociente de duas classes; a última linha é a média dos estágios.

**Origem dos dados:** Razões das médias de E-7.2a/b.

**Informações do artigo que esta tabela permite verificar:** Numba 3,3–5,1× (split) e 4,8–6,2× (simplify) mais rápida que IntKey; FloatKey mais lenta que IntKey em média 5% e 6%; Sorted ×1,4

| Estágio | N | Byte/IntKey | FloatKey/IntKey | IntKey/Numba | Sorted/IntKey |
|---|---|---|---|---|---|
| 1 | 43 | 1,41 | 1,03 | 5,29 | 3,33 |
| 2 | 139 | 1,69 | 1,03 | 6,24 | 3,88 |
| 3 | 545 | 1,68 | 1,10 | 5,55 | 4,35 |
| 4 | 2.103 | 1,74 | 1,08 | 5,70 | 4,26 |
| 5 | 8.313 | 2,11 | 1,07 | 4,92 | 4,61 |
| 6 | 32.999 | 3,08 | 1,05 | 4,82 | 4,30 |
| 7 | 116.082 | 4,67 | 1,07 | 5,26 | 4,29 |
| 8 | 217.949 | 5,94 | 1,07 | 5,79 | 4,15 |
| 9 | 348.589 | 7,43 | 1,07 | 5,38 | 4,14 |
| 10 | 491.358 | 11,77 | 1,03 | 5,83 | 3,94 |
| 11 | 639.415 | 22,49 | 1,04 | 5,53 | 3,91 |
| 12 | 791.714 | 17,27 | 1,06 | 5,72 | 4,20 |
|  | média | 6,77 | 1,06 | 5,50 | 4,11 |


### E-7.6c. Chaves: hashes distintos e posições iniciais na tabela de 2²⁰ posições

**Experimento:** E4 (campanha própria), tabela de 2²⁰ posições.

**Colunas:** **hashes distintos**: valores de hash distintos entre as N chaves. **posições iniciais**: posições distintas na tabela. **Numba**: posições esperadas com hash ideal, sondagem média medida e ideal.

**Como ler:** Poucos hashes distintos ou posições iniciais concentradas elevam colisões.

**Origem dos dados:** E4 (`e4_chaves_odeio.json`): `hashes_distintos`, `posicoes_distintas` por tipo de chave; Numba: `sondas_media_acerto` e `sondas_ideal_acerto`. 'Posições esperadas' é calculada: M·(1 − e^(−N/M)), com M = posições da tabela, o número esperado de posições iniciais distintas para N chaves com hash ideal.

**Informações do artigo que esta tabela permite verificar:** no maior tamanho (491.350): complexas 35.672 hashes e 12 posições; inteiras e float, 1.588 posições; Numba: 392.201 posições; sondagem 1,438 contra 1,441 ideal

| N | complex: hashes distintos | complex: posições iniciais | int: hashes | int: posições | IntKey: hashes | IntKey: posições | FloatKey: hashes | FloatKey: posições | Numba: posições esperadas (hash ideal) | Numba: sondagem média (acerto) | Numba: sondagem ideal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 43 | 43 | 11 | 43 | 7 | 43 | 1 | 43 | 1 | 37 | 1,000 | 1,022 |
| 139 | 110 | 12 | 139 | 13 | 139 | 1 | 139 | 1 | 107 | 1,081 | 1,079 |
| 545 | 259 | 12 | 545 | 27 | 545 | 1 | 545 | 1 | 423 | 1,420 | 1,569 |
| 2.103 | 858 | 12 | 2.103 | 53 | 2.103 | 1 | 2.103 | 1 | 1.645 | 1,502 | 1,528 |
| 8.313 | 2.160 | 12 | 8.313 | 107 | 8.313 | 1 | 8.313 | 1 | 6.520 | 1,515 | 1,515 |
| 32.999 | 4.736 | 12 | 32.999 | 213 | 32.999 | 8 | 32.999 | 8 | 25.926 | 1,507 | 1,507 |
| 116.032 | 9.436 | 12 | 116.032 | 426 | 116.032 | 64 | 116.032 | 64 | 93.757 | 1,383 | 1,397 |
| 217.713 | 18.087 | 12 | 217.713 | 852 | 217.713 | 256 | 217.713 | 256 | 178.168 | 1,343 | 1,355 |
| 348.374 | 27.740 | 12 | 348.374 | 1.682 | 348.374 | 512 | 348.374 | 512 | 254.518 | 1,977 | 1,990 |
| **491.350** | **35.672** | **12** | **491.350** | **2.330** | **491.350** | **1.588** | **491.350** | **1.588** | **392.288** | **1,438** | **1,441** |

> O E4 foi executado em campanha própria; o relatório mostra o arquivo usado.
> O E4 não grava as posições iniciais distintas da Numba; a coluna 'posições esperadas' é o valor esperado para um hash ideal, não uma medição.

<a id="apendice"></a>

## Apêndice. Números do artigo que não vêm dos dados desta campanha

Estes números não têm tabela de evidência porque não saem de medição; para cada um, a origem.

1. **Citados da literatura**: os 72 bits (9 bytes) por face e a razão de 0,25 referência por face da representação de de Figueiredo; as 14 subdivisões e o mapa de 16385² amostras (Sußner et al.); as malhas de 200 a 300 mil triângulos por quadro; as 12 a 15 instâncias de Angriman et al. (a escolha de 10⁵ permutações é decisão do projeto).
2. **Aritmética sobre larguras e escalas**: ver as tabelas E-4c, E-4f e E-6.2c, que mostram a conta.
3. **Ambiente**: o tamanho da cache L3 não é gravado pela campanha; o relatório não o reproduz (tabela E-6.3b mostra o que foi gravado).
4. **Teoria**: as demonstrações da Seção 5 e a equivalência entre normalidade e teste t não têm dados.
5. **Número de execuções de corretude e E4**: vêm de arquivos próprios (`--corretude`, `--chaves`); se o arquivo não foi fornecido, as tabelas correspondentes aparecem como "dados não fornecidos".
