# Simplificação de malhas hexagonais em uma representação concisa

Código do artigo *Simplificação de malhas hexagonais em uma representação concisa*: as implementações da nuvem de faces, a verificação de corretude e os experimentos de desempenho (E1–E4 e A/A) descritos no texto.

> **Licença:** MIT (veja o arquivo `LICENSE`).

## Instalação

Python 3.9 ou mais novo. Seis das sete implementações e toda a análise usam apenas a biblioteca padrão. A classe `numba` precisa de Numba:

```
pip install -e .            # só biblioteca padrão
pip install -e ".[numba]"   # com a classe Numba
```

## Estrutura

```
malha_hex/
├── nuvem/          as sete implementações da nuvem de faces (dotted, slots, byte, intkey, floatkey, sorted, numba)
├── leitura.py      leitura e assinatura comuns a todas as classes
├── util/           balanceamento e geradores de refino
├── corretude/      oráculo, verificador geométrico, fuzz, propriedades, auditoria exaustiva e mutantes
├── experimentos/   E1 ciclo, E2 tempo × tamanho, E3 split × simplify, E4 chaves, A/A, campanha (orquestrador)
│   └── comum/      configuração, medida de tempo, sondas, crescimento, memória, contagem
├── analise/        teste de tolerância, A/A, regimes frio/quente, execuções instáveis
└── relatorio/      relatórios curto e longo (tabelas e figuras do artigo, e tabelas para verificar os números do texto)
configs/            configurações prontas da campanha: artigo.json (a do artigo) e rapida.json (teste de ~30 s)
resultados/         saída dos experimentos (não versionada)
docs/               glossário e estrutura da saída
```

## Uso

Todos os comandos rodam de qualquer diretório.

Verificação de corretude (um JSON por experimento):

```
python -m malha_hex.corretude.executar --rapido --saida resultados/minha_campanha/corretude
```

Campanha de desempenho (serial, retomável; reexecutar o mesmo comando só faz o que falta):

```
python -m malha_hex.experimentos.campanha campanha --preset niveis --R_exec 2 --n_exec3 1 --n_exec1 1 \
    --n_estagios 3 --R 8 --m 2 --k 15 --k_acessos 50 --saida resultados/minha_campanha --tag T --so e2,e3,e1
python -m malha_hex.experimentos.campanha status --saida resultados/minha_campanha
```

Análise estatística dos resultados de uma campanha:

```
python -m malha_hex.analise.teste_tolerancia testa --dados resultados/minha_campanha --eps 0.20
python -m malha_hex.analise.teste_tolerancia e3    --dados resultados/minha_campanha
python -m malha_hex.analise.aa --dados resultados/minha_campanha --eps 0.20
```

Relatórios (tabelas e figuras do artigo e tabelas de verificação, em Markdown):

```
python -m malha_hex.relatorio --dados resultados/minha_campanha --corretude resultados/minha_campanha/corretude \
    --chaves resultados/minha_campanha/chaves/e4_chaves_T.json --saida resultados/minha_campanha/relatorio
```

A organização da pasta de resultados está em `docs/ESTRUTURA_SAIDA.md` e os nomes usados em código e JSON, em `docs/glossario.md`.

## Reproduzindo os resultados do artigo

Os resultados do artigo vêm de uma campanha (C5) com 12 estágios de crescimento, 8 execuções de tempo por classe (E2), 4 de split × simplify (E3), 4 de ciclo e memória (E1) e 30 execuções do controle A/A, num total de 336 trabalhos. Use o Python com Numba (`pip install -e ".[numba]"`) e uma máquina sem outra carga: as medidas são de tempo. Todos os comandos abaixo são retomáveis (rodar de novo só faz o que falta).

```
# 1. campanha de desempenho: E2, E3, E1 e A/A (a campanha do artigo levou cerca de 9 horas)
python -m malha_hex.experimentos.campanha campanha --config configs/artigo.json
python -m malha_hex.experimentos.campanha status --saida resultados/C5

# 2. E4 (chaves e colisões de hash): dez estágios, até cerca de 491 mil faces
python -m malha_hex.experimentos.e4_chaves --preset parcial --n_estagios 10 --saida resultados/C5 --tag T

# 3. verificação de corretude completa (sem --rapido)
python -m malha_hex.corretude.executar --saida resultados/C5/corretude

# 4. relatórios (curto e longo): os testes estatísticos (ε = 20 %, referência L* no primeiro estágio) já vêm configurados
python -m malha_hex.relatorio --dados resultados/C5 --corretude resultados/C5/corretude \
    --chaves resultados/C5/chaves/e4_chaves_T.json --saida resultados/C5/relatorio
```

O `configs/artigo.json` guarda todos os argumentos da campanha do artigo; as mesmas opções também podem ser dadas na linha de comando (`--preset parcial --R_exec 8 --n_exec3 4 --n_exec1 4 --n_estagios 12 --saida resultados/C5 --tag C5`), e uma opção dada na linha de comando vale mais que o arquivo (por exemplo, `--saida outra_pasta`).

**Campanha rápida (cerca de 30 segundos).** Para só conferir que a instalação e os experimentos funcionam e ver o formato dos arquivos de saída:

```
python -m malha_hex.experimentos.campanha campanha --config configs/rapida.json
python -m malha_hex.analise.teste_tolerancia testa --dados resultados/rapida --eps 0.20
python -m malha_hex.relatorio --dados resultados/rapida --so curto
```

O último comando gera o relatório curto em `resultados/rapida/relatorio/relatorio_curto.md` (com `--so longo` sai o longo; sem `--so`, os dois, em cerca de 25 segundos). Como a campanha rápida não tem A/A, E4, nem os 12 estágios do artigo, as tabelas que dependem desses dados são omitidas ou saem marcadas como "dados não fornecidos", e o programa lista no fim quais foram. As tabelas e figuras que saem têm o formato do relatório do artigo, mas com números sem valor científico.

Ela usa 4 estágios (até cerca de 2 mil faces), 2 execuções por classe e poucas repetições, e roda E2, E3 e E1 nas sete classes. Não reproduz o artigo: os tempos medidos não servem para conclusões, e o relatório só fica completo com a campanha do artigo. Para fazer a sua própria configuração, copie um dos arquivos de `configs/` e mude os valores (as chaves são os nomes das opções de linha de comando, sem `--`; chaves que começam com `_` são comentários).

Os demais parâmetros da campanha (R = 16, m = 5, k = 100, k_acessos = 2000, semente 12345, aquecimento de 1 rodada) são os padrões do código e já são os do artigo. Os tamanhos de malha por estágio (de 43 a cerca de 791 mil faces) são determinísticos, com variação inferior a 1% nos últimos estágios. Os tempos dependem da máquina: espere as mesmas conclusões, mas não os mesmos números de tempo. O relatório registra o ambiente em que a campanha rodou.

## Citação

Veja `CITATION.cff`.