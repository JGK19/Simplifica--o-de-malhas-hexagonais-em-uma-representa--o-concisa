"""Tabela do E4 (chaves e posicoes iniciais na tabela). O E4 vem de uma campanha propria (`--chaves`)."""
import math

from .nucleo import Tabela, milhar, pt


def tabelas(E4, origem_arquivo=""):
    if not E4:
        return []
    est = E4["estagios"]
    lin = []
    for e in est:
        M = e["complex"]["posicoes_tabela"]
        esp = M * (1 - math.exp(-e["N"] / M))
        nb = e["numba"]
        lin.append([milhar(e["N"]),
                    milhar(e["complex"]["hashes_distintos"]), milhar(e["complex"]["posicoes_distintas"]),
                    milhar(e["int"]["hashes_distintos"]), milhar(e["int"]["posicoes_distintas"]),
                    milhar(e["intkey"]["hashes_distintos"]), milhar(e["intkey"]["posicoes_distintas"]),
                    milhar(e["floatkey"]["hashes_distintos"]), milhar(e["floatkey"]["posicoes_distintas"]),
                    (milhar(nb["posicoes_distintas"]) if nb.get("posicoes_distintas") is not None else milhar(esp) + " (esperado)"), pt(nb["sondas_media_acerto"], 3), pt(nb["sondas_ideal_acerto"], 3)])
    cab = ["N", "complex: hashes distintos", "complex: posições iniciais", "int: hashes", "int: posições", "IntKey: hashes", "IntKey: posições",
           "FloatKey: hashes", "FloatKey: posições", "Numba: posições iniciais", "Numba: sondagem média (acerto)", "Numba: sondagem ideal"]
    return [Tabela("E-7.6c", "Chaves: hashes distintos e posições iniciais na tabela de 2²⁰ posições", cab, lin,
                   f"E4 (`{origem_arquivo or 'e4_chaves_*.json'}`): `hashes_distintos`, `posicoes_distintas` por tipo de chave; Numba: `sondas_media_acerto` e `sondas_ideal_acerto`. "
                   "Numba: `posicoes_distintas` medida quando o arquivo a traz; senão, o valor esperado para hash ideal, M·(1 − e^(−N/M)), marcado '(esperado)'.",
                   ["no maior tamanho (491.350): complexas 35.672 hashes e 12 posições; inteiras e float, 1.588 posições", "Numba: 392.201 posições; sondagem 1,438 contra 1,441 ideal"],
                   destaque={(len(lin) - 1, j) for j in range(len(cab))}, secao="7.6",
                   notas=["O E4 foi executado em campanha própria; o relatório mostra o arquivo usado.", "Arquivos de E4 antigos não gravam as posições iniciais da Numba; nesse caso a coluna mostra o valor esperado, marcado '(esperado)'."])]