"""python -m malha_hex.relatorio --dados PASTA [--corretude PASTA] [--chaves ARQUIVO] [--saida PASTA] [--rapido] [--refazer] [--so curto|longo]"""
import argparse
import os

from . import montagem


def main(argv=None):
    ap = argparse.ArgumentParser(description="Gera os relatorios curto e longo a partir dos resultados de uma campanha.")
    ap.add_argument("--dados", required=True, help="pasta da campanha (com tempo/, split_simplify/, ciclo/, controle_aa/ ou tudo na mesma pasta)")
    ap.add_argument("--corretude", help="pasta com os arquivos da corretude (fuzz_comum.json ...)")
    ap.add_argument("--chaves", help="arquivo e4_chaves_*.json (o E4 pode vir de outra campanha)")
    ap.add_argument("--saida", help="pasta de saida (padrao: <dados>/relatorio)")
    ap.add_argument("--rapido", action="store_true", help="poucas permutacoes/reamostragens (so para teste; os p mudam)")
    ap.add_argument("--refazer", action="store_true", help="ignora o cache das estatisticas")
    ap.add_argument("--so", choices=("curto", "longo"), help="gera so um dos relatorios")
    a = ap.parse_args(argv)
    saida = a.saida or os.path.join(a.dados, "relatorio")
    c, est, TB, fontes = montagem.reune(a.dados, a.corretude, a.chaves, os.path.join(saida, "_cache"), a.rapido, a.refazer)
    saidas, faltam = montagem.escreve(c, est, TB, fontes, saida, (a.so,) if a.so else ("curto", "longo"))
    for s in saidas:
        print("gerado:", s)
    if faltam:
        print("sem dados para:", ", ".join(faltam))


if __name__ == "__main__":
    main()