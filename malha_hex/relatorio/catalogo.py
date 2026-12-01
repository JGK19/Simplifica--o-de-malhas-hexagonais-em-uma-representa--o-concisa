"""Ordem dos relatorios: a ordem de aparicao no artigo. Cada item: (id, tipo) com tipo 'tabela' ou 'figura'."""

# --- relatorio curto: as tabelas e figuras do artigo, na ordem em que aparecem
CURTO = [("A1", "tabela"), ("A2", "tabela"), ("A3", "tabela"), ("A4", "figura"), ("A5", "tabela"), ("A6", "figura"), ("A7", "tabela"),
         ("E-7.3d", "tabela"), ("E-7.3e", "tabela"), ("A9", "tabela"), ("A10", "tabela"), ("A11", "figura"), ("A12", "figura"), ("A13", "tabela")]
LEGENDA_CURTO = {"E-7.3d": "A8 (regime frio)", "E-7.3e": "A8 (regime quente)"}

# --- relatorio longo: secao -> (titulo, itens); em cada secao, primeiro os itens do artigo, depois as evidencias
LONGO = [
    ("4", "Seção 4. Implementação", ["A1", "E-4a", "E-4b", "E-4c", "E-4d", "E-4e", "E-4f"]),
    ("6.2", "Seção 6.2. Crescimento da malha", ["E-6.2a", "E-6.2b", "E-6.2c"]),
    ("6.3", "Seção 6.3. Configuração", ["A2", "E-6.3b"]),
    ("6.4", "Seção 6.4. Variável analisada e tolerância", ["E-6.4a-split", "E-6.4a-simplify", "E-6.4b"]),
    ("6.5", "Seção 6.5. Controle, A/A e escolha de ε", ["E-6.5a", "E-6.5b", "E-6.5c", "E-6.5d", "E-6.5e", "E-6.5f", "E-6.5g-split", "E-6.5g-simplify"]),
    ("7.1", "Seção 7.1. Corretude", ["A3", "E-7.1a", "E-7.1b", "E-4b", "E-7.1e"]),
    ("7.2", "Seção 7.2. Tempo contra tamanho", ["A4", "A5", "E-7.2a", "E-7.2b", "E-7.2c1-split", "E-7.2c1-simplify", "E-7.2c2-split", "E-7.2c2-simplify", "E-7.2d",
                                              "E-7.2e-split", "E-7.2e-simplify", "E-7.2e2", "E-7.2f-split-frio", "E-7.2f-split-quente", "E-7.2f-simplify-frio", "E-7.2f-simplify-quente",
                                              "E-7.2g-split", "E-7.2g-simplify", "E-7.2h1", "E-7.2h2"]),
    ("7.3", "Seção 7.3. Teste de tempo constante", ["A6", "A7", "E-7.3a", "E-7.3b", "E-7.3c", "E-7.3d", "E-7.3e", "E-7.3f", "E-7.3g-split", "E-7.3g-simplify", "A9", "E-7.3h", "E-7.3i"]),
    ("7.4", "Seção 7.4. Ciclo completo e memória", ["E-7.4a", "A10", "A11", "E-7.4b1", "E-7.4b2", "E-7.4c"]),
    ("7.5", "Seção 7.5. Custo do simplify e da regra de rede", ["A12", "A13", "E-7.5a", "E-7.5b", "E-7.5c", "E-7.5d1", "E-7.5d2", "E-7.5d3"]),
    ("7.6", "Seção 7.6. Por que as implementações diferem", ["E-7.6a-split", "E-7.6a-simplify", "E-7.6a-razao", "E-7.6b-split", "E-7.6b-simplify", "E-7.6c"]),
]
FIGURAS = {"A4": "tempo_vs_N", "A6": "limite_beta", "A11": "memoria_total", "A12": "razoes_vs_N"}
TITULO_FIG = {"A4": "Tempo por operação contra o tamanho da malha (E2, tempo padrão)", "A6": "β por execução, β̄, U e δ (E2)",
              "A11": "Memória total ao longo do ciclo (E1)", "A12": "Razões por tamanho (E3, E1, E2)"}