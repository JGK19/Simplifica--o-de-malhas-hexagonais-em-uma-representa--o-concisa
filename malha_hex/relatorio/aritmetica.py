"""Contas que nao vem de medicao: aparecem com a conta, para o leitor refazer. Mais as medicoes de objetos (Tabela 1)."""
import sys

from .nucleo import NOME, Tabela, milhar, pt


def tabelas(c=None, e_b=4):
    TB = []
    lin = [["bits por face (tipo 3 + escala 5)", "8"], ["âncora (dois inteiros)", "64"], ["total por face", "72 bits = 9 bytes"],
           ["contador de ao menos um byte a mais", "80 bits = 10 bytes"], ["acréscimo", pt(100 * (10 - 9) / 9, 0) + "%"]]
    TB.append(Tabela("E-4c", "Memória por face: representação e contador", ["Quantidade", "Valor"], lin, "Aritmética sobre as larguras da representação (Seção 4); não há medição.",
                     ["9 bytes por face", "o contador elevaria para 10 bytes (11%)"], secao="4"))
    lin = []
    for R in (14, 15, 16, 18, 19):
        bits = 2 * R + 2 * e_b + 9
        lin.append([str(R), str(bits), "sim" if bits <= 53 else "não", "sim" if bits <= 55 else "não", "sim" if bits <= 62 else "não"])
    TB.append(Tabela("E-4f", f"Largura da chave inteira, 2R + 2e_b + 9 bits (e_b = {e_b})", ["R", "Bits da chave", "Cabe em 53 (FloatKey)", "Cabe em 55 (Numba)", "Cabe em 62 (Sorted)"], lin,
                     "Fórmula do artigo; limites: mantissa do float (53), 55 bits de magnitude na Numba, 62 na Sorted.",
                     ["45 bits com R=14; 47 com R=15; 49 com R=16", "R ≤ 18 (FloatKey), R ≤ 19 (Numba)"], secao="4"))
    if c is not None and len(c.N()) >= 6:  # a extrapolacao usa os seis primeiros niveis; campanhas curtas pulam a tabela
        N = c.N()
        r = N[5] / N[4]
        lin = [[str(k + 1), milhar(N[k])] for k in range(6)] + [["razão entre níveis consecutivos (6º/5º)", pt(r, 2)],
                                                                 ["nível 12 completo ≈ N₆ × razão⁶", milhar(N[5] * r ** 6)]]
        TB.append(Tabela("E-6.2c", "Tamanho de uma malha com níveis completos", ["Nível concluído", "Faces (N)"], lin,
                         "Os seis primeiros estágios (níveis concluídos) de E-6.2a; extrapolação para o nível 12 com a razão entre níveis.", ["doze níveis completos exigiriam ≈10⁸ faces"], secao="6.2"))
    return TB


def objetos():
    """bytes medidos agora com sys.getsizeof, usando as classes reais de valor (Dotted e Slots)"""
    from ..nuvem.pontilhada import DOTTED
    from ..nuvem.slots import Face
    return dict(complex=sys.getsizeof(complex(1.5, 2.5)), int=sys.getsizeof(1 << 40), float=sys.getsizeof(1.5),
                dic=sys.getsizeof(DOTTED({"t": 1000, "s": 1000})), slots=sys.getsizeof(Face(1000, 1000)))


def tabela1(c):
    o = objetos()
    esp = [("dotted", f"complex ({o['complex']})", f"dicionário por face ({o['dic']})"), ("slots", f"complex ({o['complex']})", f"objeto de dois campos ({o['slots']})"),
           ("byte", f"complex ({o['complex']})", "inteiro (0)"), ("intkey", f"int ({o['int']})", "inteiro (0)"), ("floatkey", f"float ({o['float']})", "inteiro (0)"),
           ("numba", "56 bits", "8 bits"), ("sorted", "int em vetor (8)", "bytearray (1)")]
    lin = []
    for cl, ch, va in esp:
        tot = "—"
        if cl in c.classes and c.memoria.get(cl):
            sub = [k for k in c.memoria[cl][0] if k["fase"] == "subida"]
            k = min(sub, key=lambda k: abs(k["N"] - 491000))
            tot = f"{pt(k['bytes_malha'] / k['N'], 1)} (N = {milhar(k['N'])})"
        lin.append([NOME[cl], ch, va, tot])
    return Tabela("A1", "Implementações da cloud F: bytes dos objetos e total por face", ["Classe", "Chave (bytes)", "Valor (bytes)", "Total por face (B)"], lin,
                  f"Bytes dos objetos: `sys.getsizeof` medido agora, em CPython {sys.version.split()[0]} (o artigo usa 3.13: as diferenças entre versões aparecem aqui). "
                  "Total por face: E1 memória, `bytes_malha`/`N` no checkpoint de subida mais próximo de 491 mil faces (tabela do dicionário e vetores incluídos).",
                  ["275, 123, 75, 75, 67, 17 e 10 B/face"], secao="4")