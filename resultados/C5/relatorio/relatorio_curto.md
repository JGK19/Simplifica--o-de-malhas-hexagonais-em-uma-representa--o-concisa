# Relatório curto: tabelas e figuras do artigo, na ordem em que aparecem

Gerado em 30/11/2026 22:59 a partir de `resultados/C5` (campanha `C5`, CPython 3.13.2).
Modo da estatística: **completo** (permutações 100.000; bootstrap 10.000; ε = 0.2).
Corretude: `resultados/C5/corretude`. E4 (chaves): `resultados/C5/chaves/e4_chaves_odeio.json`.

Cada item traz de qual experimento vem, o que é cada coluna e como ler.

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


*Artigo: A8 (regime frio)*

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


*Artigo: A8 (regime quente)*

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

