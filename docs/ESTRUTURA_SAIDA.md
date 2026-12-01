# Estrutura dos resultados

Tudo que os experimentos gravam fica em `resultados/<campanha>/` (a pasta `resultados/` não é versionada). O caminho é definido por `--saida` (padrão `resultados/campanha`).

```
resultados/<campanha>/
├── plano/
│   ├── plano.json        trabalhos planejados, semente da ordem e Config usada (a retomada usa este arquivo)
│   ├── log.txt           uma linha por trabalho executado
│   └── configs/          a Config de cada trabalho (`*_cfg.json`)
├── tempo/                E2: e2_<classe>_<tag>_x<exec>_<modo>[_e<estagio>].json  e  e2_<classe>_<tag>_x<exec>_estrutural.json
├── split_simplify/       E3: e3_<classe>_<tag>_x<exec>.json
├── ciclo/                E1: e1_<classe>_<tag>_x<exec>_<tempo|memoria>[_logdobrado].json
├── controle_aa/          A/A: aa_<classe>_<tag>_x<exec>_<modo>.json
├── chaves/               E4 e chamada njit: e4_chaves_<tag>.json, chamada_njit_<tag>.json
├── relatorio/            relatorio_curto.md, relatorio_longo.md, figuras/, _cache/ (estatísticas calculadas; apague para recalcular)
└── corretude/            fuzz_comum.json, refino_parcial.json, foco_profundidade.json, refino_uniforme.json,
                          identidade.json, completude.json, exaustivo.json, mutantes.json
```

Cada JSON de experimento tem `{"ambiente": ..., "dados": ...}`; `ambiente` guarda Python, sistema, CPU, bibliotecas, carga da máquina e o sha1 dos arquivos de código usados (`sha1_arquivos`). Os formatos de `dados` estão nos docstrings de cada módulo em `malha_hex/experimentos/`.

## Leitura

Os módulos de `malha_hex/analise/` procuram os arquivos tanto em `<pasta>` quanto em `<pasta>/<subpasta>/` (função `achar` em `analise/teste_tolerancia.py`), portanto aceitam a organização nova e campanhas antigas com todos os arquivos na mesma pasta.