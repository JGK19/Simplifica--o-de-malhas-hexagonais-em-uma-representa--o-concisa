# Relatório curto: tabelas e figuras do artigo, na ordem em que aparecem

Gerado em 30/11/2026 23:38 a partir de `resultados/rapida` (campanha `Q`, CPython 3.13.2).
Modo da estatística: **completo** (permutações 100.000; bootstrap 10.000; ε = 0.2).
Corretude: `não fornecida`. E4 (chaves): `não fornecido`.

Cada item traz de qual experimento vem, o que é cada coluna e como ler.

### A1. Implementações da cloud F: bytes dos objetos e total por face

**Experimento:** Medição de objetos (`sys.getsizeof`) feita ao gerar o relatório, mais a memória total da malha medida no ciclo E1 (execução de memória).

**Colunas:** **Chave** e **Valor**: tipo do objeto e, entre parênteses, os bytes que ele ocupa por face. **Total por face**: memória da malha inteira dividida por N, incluindo a tabela do dicionário ou os vetores.

**Como ler:** A soma de chave e valor não é o total: a tabela do dicionário (índice e entradas) também ocupa memória por face.

**Origem dos dados:** Bytes dos objetos: `sys.getsizeof` medido agora, em CPython 3.13.2 (o artigo usa 3.13: as diferenças entre versões aparecem aqui). Total por face: E1 memória, `bytes_malha`/`N` no checkpoint de subida mais próximo de 491 mil faces (tabela do dicionário e vetores incluídos).

**Informações do artigo que esta tabela permite verificar:** 275, 123, 75, 75, 67, 17 e 10 B/face

| Classe | Chave (bytes) | Valor (bytes) | Total por face (B) |
|---|---|---|---|
| Dotted | complex (32) | dicionário por face (200) | 267,1 (N = 2.103) |
| Slots | complex (32) | objeto de dois campos (48) | 115,1 (N = 2.103) |
| Byte | complex (32) | inteiro (0) | 67,1 (N = 2.103) |
| IntKey | int (32) | inteiro (0) | 63,1 (N = 2.103) |
| FloatKey | float (24) | inteiro (0) | 59,1 (N = 2.103) |
| Numba | 56 bits | 8 bits | 15,6 (N = 2.103) |
| Sorted | int em vetor (8) | bytearray (1) | 10,0 (N = 2.103) |


### A2. Parâmetros efetivos dos experimentos

**Experimento:** Configuração gravada em cada arquivo da campanha e contagem dos arquivos.

**Colunas:** **Parâmetro**: o que foi configurado. **Valor**: o valor usado. **Origem**: de onde o relatório o leu.

**Como ler:** Estes são os valores efetivos desta campanha; o texto do artigo os justifica.

**Origem dos dados:** `meta.config` do primeiro arquivo do E2 e contagem dos arquivos da campanha.

**Informações do artigo que esta tabela permite verificar:** k=100, m=5+1, execuções 8/4/4, controle no nível 4, 30 A/A, buffer 128 MB

| Parâmetro | Valor | Origem |
|---|---|---|
| Estágios (tamanhos distintos) | 4 | campo `n_estagios` |
| Profundidade máxima R | 8 | campo `R` |
| Limite de splits por estágio | 20.000 | campo `max_ops` |
| Passadas de balanceamento | 4 | campo `passadas_balanco` |
| Sondas por lote (k) | 15 | campo `k` |
| Rodadas por malha (m) + aquecimento | 2 + 1 | campos `m`, `aquecimento` |
| Nível do controle | 4 | campo `nivel_controle` |
| Buffer de expulsão da cache (MB) | 128 | campo `buffer_cache_mb` |
| Execuções do E2 (por classe) | 2 | contagem de arquivos de tempo |
| Execuções do E3 (por classe) | 1 | contagem de arquivos |
| Execuções do E1 de tempo (por classe) | 1 | contagem de arquivos |
| Execuções do A/A (por classe) | 0 | contagem de arquivos |
| Semente da campanha | 12345 | campo `semente` |
| Coleta de lixo | off | campo `gc_modo` |


### A3

*(dados não fornecidos para esta tabela)*

### A4. Tempo por operação contra o tamanho da malha (E2, tempo padrão)

**Experimento:** E2, tempo padrão.

**Colunas:** Eixos logarítmicos: N (faces) e tempo por operação (µs); uma curva por implementação.

**Como ler:** Curva horizontal = custo constante.

![Tempo por operação contra o tamanho da malha (E2, tempo padrão)](figuras/tempo_vs_N.png)

### A5. Tempo médio (µs) com 43 faces e com 2.103 faces, e razão

**Experimento:** E2 (tempo contra tamanho), tempo padrão.

**Colunas:** **menor N / maior N**: tempo médio por operação (µs) no primeiro e no último estágio. **razão**: maior N sobre menor N.

**Como ler:** Uma razão próxima de 1 indica custo quase independente do tamanho.

**Origem dos dados:** E2, tempo padrão: primeiro e último estágio de E-7.2a/b.

**Informações do artigo que esta tabela permite verificar:** 11,4 a 16,6 vezes; Numba 1,0 µs e Dotted 75,9 µs em ≈792 mil

| Classe | split: menor N | split: maior N | split: razão | simplify: menor N | simplify: maior N | simplify: razão |
|---|---|---|---|---|---|---|
| Dotted | 4,77 | 7,19 | 1,5 | 9,31 | 10,35 | 1,1 |
| Slots | 4,52 | 6,99 | 1,5 | 7,25 | 8,23 | 1,1 |
| Byte | 5,95 | 7,50 | 1,3 | 12,53 | 10,78 | 0,9 |
| IntKey | 3,04 | 4,38 | 1,4 | 4,88 | 4,81 | 1,0 |
| FloatKey | 3,24 | 5,08 | 1,6 | 5,48 | 6,23 | 1,1 |
| Numba | 2,45 | 1,46 | 0,6 | 1,55 | 1,39 | 0,9 |
| Sorted | 9,32 | 11,06 | 1,2 | 16,44 | 18,76 | 1,1 |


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
| Dotted | split | 0,086 | 0,370 | 322 | 0,40 | 0,418 | 0,726 | não |
| Dotted | simplify | 0,017 | 0,034 | 14 | 0,40 | 0,419 | 0,057 | não |
| Slots | split | 0,195 | 0,700 | 1.423 | 0,60 | 0,211 | 1,000 | não |
| Slots | simplify | 0,048 | 0,053 | 23 | 0,50 | 0,294 | 1,000 | não |
| Byte | split | 0,096 | 0,481 | 548 | 0,70 | 0,110 | 0,717 | não |
| Byte | simplify | −0,022 | 0,357 | 301 | 0,40 | 0,420 | 0,455 | não |
| IntKey | split | 0,091 | 0,207 | 124 | 0,90 | 0,023 | 0,875 | não |
| IntKey | simplify | −0,023 | −0,009 | -3 | −0,40 | 0,419 | 0,020 | constante |
| FloatKey | split | 0,129 | 0,580 | 855 | 0,70 | 0,110 | 0,772 | não |
| FloatKey | simplify | 0,020 | 0,140 | 72 | 0,60 | 0,210 | 0,394 | não |
| Numba | split | −0,043 | 0,507 | 618 | 0,00 | 1,000 | 0,490 | não |
| Numba | simplify | 0,046 | 0,223 | 138 | 0,40 | 0,419 | 0,496 | não |
| Sorted | split | 0,046 | 0,058 | 25 | 0,90 | 0,023 | 0,426 | não |
| Sorted | simplify | 0,027 | 0,074 | 33 | 1,00 | 0,003 | 0,229 | não |


*Artigo: A8 (regime frio)*

### E-7.3d. Teste de tempo constante com cache fria

**Experimento:** E2, regime frio.

**Colunas:** **Classe** e **Operação**: a combinação testada. **β̄**: média, entre as execuções, da inclinação de ln Y contra ln N (Y = tempo do alvo / tempo do controle). Se o custo fosse constante, β seria zero. **U**: limite superior unilateral de 95% para β (distribuição t). **Cresc. (%)**: o maior crescimento do custo, de N̄mín a N̄máx, compatível com U, (N̄máx/N̄mín)^U − 1. **ρ̄**: correlação de postos de Spearman entre Y e N, média das execuções. **p_assoc**: p da ausência de associação, por permutação. **p_tol**: p do teste de que β está abaixo da margem δ, com correção de Holm entre split e simplify. **Leitura**: *constante* (sem associação detectável e dentro da tolerância), *dentro da tolerância* (há associação, mas o limite superior fica abaixo da margem), *não* (não se pode afirmar tolerância).

**Como ler:** Mesma análise de A7 com o tempo frio.

**Origem dos dados:** E2: mesma análise de A7 sobre `ns_<op>_frio` (primeiro acesso, cache expulsa).

**Informações do artigo que esta tabela permite verificar:** nenhuma combinação aprova; Cresc. de 45% a 2.069%

| Classe | Operação | β̄ | U | Cresc. (%) | ρ̄ | p_assoc | p_tol | Leitura |
|---|---|---|---|---|---|---|---|---|
| Dotted | split | 0,081 | 0,363 | 310 | 0,70 | 0,109 | 0,992 | não |
| Dotted | simplify | 0,046 | 0,334 | 266 | 0,10 | 0,886 | 0,992 | não |
| Slots | split | 0,209 | 0,366 | 315 | 0,90 | 0,024 | 0,952 | não |
| Slots | simplify | 0,045 | 0,179 | 100 | 0,20 | 0,733 | 0,940 | não |
| Byte | split | 0,123 | 0,156 | 84 | 0,80 | 0,064 | 0,978 | não |
| Byte | simplify | −0,006 | 0,423 | 419 | 0,40 | 0,420 | 0,581 | não |
| IntKey | split | 0,128 | 0,320 | 248 | 0,80 | 0,060 | 0,885 | não |
| IntKey | simplify | −0,008 | 0,148 | 78 | −0,10 | 0,886 | 0,268 | não |
| FloatKey | split | 0,128 | 0,318 | 244 | 0,70 | 0,110 | 0,887 | não |
| FloatKey | simplify | 0,041 | 0,246 | 161 | 0,60 | 0,210 | 0,880 | não |
| Numba | split | −0,082 | 0,606 | 956 | −0,30 | 0,558 | 0,447 | não |
| Numba | simplify | 0,058 | 0,373 | 327 | 0,30 | 0,558 | 0,569 | não |
| Sorted | split | 0,046 | 0,061 | 27 | 0,90 | 0,023 | 0,506 | não |
| Sorted | simplify | 0,033 | 0,122 | 60 | 0,60 | 0,210 | 0,506 | não |


*Artigo: A8 (regime quente)*

### E-7.3e. Teste de tempo constante com cache quente

**Experimento:** E2, regime quente.

**Colunas:** **Classe** e **Operação**: a combinação testada. **β̄**: média, entre as execuções, da inclinação de ln Y contra ln N (Y = tempo do alvo / tempo do controle). Se o custo fosse constante, β seria zero. **U**: limite superior unilateral de 95% para β (distribuição t). **Cresc. (%)**: o maior crescimento do custo, de N̄mín a N̄máx, compatível com U, (N̄máx/N̄mín)^U − 1. **ρ̄**: correlação de postos de Spearman entre Y e N, média das execuções. **p_assoc**: p da ausência de associação, por permutação. **p_tol**: p do teste de que β está abaixo da margem δ, com correção de Holm entre split e simplify. **Leitura**: *constante* (sem associação detectável e dentro da tolerância), *dentro da tolerância* (há associação, mas o limite superior fica abaixo da margem), *não* (não se pode afirmar tolerância).

**Como ler:** Mesma análise de A7 com o tempo quente.

**Origem dos dados:** E2: mesma análise de A7 sobre `ns_<op>_quente` (segundo acesso).

**Informações do artigo que esta tabela permite verificar:** simplify de IntKey/FloatKey e split de Numba constantes; simplify de Numba dentro da tolerância

| Classe | Operação | β̄ | U | Cresc. (%) | ρ̄ | p_assoc | p_tol | Leitura |
|---|---|---|---|---|---|---|---|---|
| Dotted | split | 0,078 | 0,257 | 172 | 0,40 | 0,419 | 0,767 | não |
| Dotted | simplify | −0,017 | 0,318 | 245 | 0,10 | 0,886 | 0,443 | não |
| Slots | split | 0,136 | 0,933 | 3.665 | 0,30 | 0,560 | 1,000 | não |
| Slots | simplify | 0,054 | 0,133 | 68 | 0,60 | 0,211 | 1,000 | não |
| Byte | split | 0,048 | 0,781 | 1.987 | 0,30 | 0,561 | 0,502 | não |
| Byte | simplify | −0,041 | 0,245 | 160 | −0,20 | 0,733 | 0,303 | não |
| IntKey | split | 0,003 | 0,508 | 621 | −0,10 | 0,886 | 0,341 | não |
| IntKey | simplify | −0,035 | 0,155 | 83 | −0,30 | 0,561 | 0,224 | não |
| FloatKey | split | 0,085 | 0,708 | 1.469 | 0,20 | 0,730 | 0,619 | não |
| FloatKey | simplify | −0,005 | 0,012 | 5 | −0,40 | 0,420 | 0,034 | constante |
| Numba | split | 0,087 | 0,090 | 42 | 0,40 | 0,422 | 0,995 | não |
| Numba | simplify | 0,021 | 0,113 | 55 | 0,40 | 0,420 | 0,329 | não |
| Sorted | split | 0,048 | 0,053 | 23 | 0,80 | 0,062 | 0,799 | não |
| Sorted | simplify | 0,021 | 0,023 | 9 | 0,80 | 0,062 | 0,009 | constante |


### A9. L* e pontos de mudança de nível (tempo padrão, ε = 20%)

**Experimento:** E2, tempo padrão.

**Colunas:** **L\***: maior tamanho (em faces) até o qual o custo permanece dentro da tolerância em relação ao estágio de 43 faces; '(todos)' = todos os estágios aceitos. **1ª e 2ª mud.**: tamanho do primeiro estágio de cada novo trecho de nível constante de Y; **Salto**: variação do nível médio de Y em relação ao trecho anterior.

**Como ler:** L* diz até onde vale a tolerância; as mudanças mostram onde o custo salta.

**Origem dos dados:** E2: L* pela sequência de hipóteses (referência: 43 faces); pontos de mudança por programação dinâmica (critério de Schwarz); Salto: variação do nível médio de Y em relação ao trecho anterior.

**Informações do artigo que esta tabela permite verificar:** L* de cada combinação; mudanças de nível e saltos

| Classe | Operação | L* | 1ª mud.: faces | Salto | 2ª mud.: faces | Salto |
|---|---|---|---|---|---|---|
| Dotted | split | 43 | 545 | +20% | — | — |
| Dotted | simplify | 2.103 (todos) | — | — | — | — |
| Slots | split | 139 | 545 | +64% | — | — |
| Slots | simplify | 2.103 (todos) | 545 | +43% | — | — |
| Byte | split | 43 | 545 | +45% | — | — |
| Byte | simplify | 2.103 (todos) | 545 | +16% | — | — |
| IntKey | split | 43 | — | — | — | — |
| IntKey | simplify | 2.103 (todos) | — | — | — | — |
| FloatKey | split | 43 | — | — | — | — |
| FloatKey | simplify | 2.103 (todos) | 545 | +3% | — | — |
| Numba | split | 43 | — | — | — | — |
| Numba | simplify | 43 | — | — | — | — |
| Sorted | split | 2.103 (todos) | 545 | +18% | — | — |
| Sorted | simplify | 2.103 (todos) | 545 | +4% | — | — |


### A10. Memória da malha no maior tamanho e ao fim da descida (MB)

**Experimento:** E1 (ciclo completo: subida e descida), execução de memória.

**Colunas:** **N** e **MB**: faces e megabytes da malha no maior tamanho (fim da subida) e ao fim da descida.

**Como ler:** A memória ao fim da descida mostra o que o interpretador não devolveu.

**Origem dos dados:** E1 memória: `bytes_malha` do último checkpoint da subida e da descida.

**Informações do artigo que esta tabela permite verificar:** 7,62 a 225,52 MB em ≈792 mil; 41,94 MB (dicionário), Numba 16,78, Sorted 0,03 ao fim

| Classe | N no maior tamanho | MB no maior tamanho | N ao fim da descida | MB ao fim da descida |
|---|---|---|---|---|
| Dotted | 2.103 | 0,56 | 8 | 0,08 |
| Slots | 2.103 | 0,24 | 8 | 0,07 |
| Byte | 2.103 | 0,14 | 8 | 0,07 |
| IntKey | 2.103 | 0,13 | 8 | 0,07 |
| FloatKey | 2.103 | 0,12 | 8 | 0,07 |
| Numba | 2.103 | 0,03 | 8 | 0,03 |
| Sorted | 2.103 | 0,02 | 8 | 0,00 |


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
| Dotted | 1,51 | 1,69 | 0,75 | 0,73 | 0,92 | 1,02 |
| Slots | 1,57 | 1,44 | 0,78 | 0,78 | 0,83 | 0,50 |
| Byte | 1,97 | 1,93 | 0,58 | 0,93 | 0,83 | 0,93 |
| IntKey | 1,59 | 1,55 | 1,35 | 1,02 | 1,14 | 1,03 |
| FloatKey | 1,69 | 1,71 | 1,03 | 0,85 | 0,95 | 0,91 |
| Numba | 0,83 | 0,86 | 1,76 | 1,72 | 0,90 | 0,78 |
| Sorted | 1,81 | 2,32 | 1,07 | 1,03 | 1,00 | 0,72 |

