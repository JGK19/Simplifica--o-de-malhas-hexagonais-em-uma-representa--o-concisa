"""Estruturas e formatacao comuns: `Tabela`, numeros em portugues, markdown."""
import math
import statistics
from dataclasses import dataclass, field

CLASSES = ("dotted", "slots", "byte", "intkey", "floatkey", "numba", "sorted")
NOME = dict(dotted="Dotted", slots="Slots", byte="Byte", intkey="IntKey", floatkey="FloatKey", numba="Numba", sorted="Sorted")
OPS = ("split", "simplify")
NOME_OP = dict(split="split", simplify="simplify")


def pt(x, nd=2):
    """decimal com virgula e milhar com ponto"""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def milhar(x):
    return pt(x, 0)


def media(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def dp(v):
    v = [x for x in v if x is not None]
    return statistics.stdev(v) if len(v) > 1 else None


def media_dp(v, nd=2):
    """'media (dp)'; sem dp quando ha uma so observacao"""
    m = media(v)
    if m is None:
        return "—"
    s = dp(v)
    return pt(m, nd) if s is None else f"{pt(m, nd)} ({pt(s, nd)})"


@dataclass
class Tabela:
    id: str                       # identificador estavel (E-7.2a ...)
    titulo: str
    colunas: list
    linhas: list                  # lista de listas de texto
    origem: str = ""              # de que arquivos/campos vem
    atende: list = field(default_factory=list)   # informacoes do artigo que a tabela permite verificar
    destaque: set = field(default_factory=set)   # {(linha, coluna)} em negrito
    notas: list = field(default_factory=list)
    secao: str = ""

    def md(self):
        esc = lambda x: str(x).replace("|", "\\|")      # a barra dentro de uma celula (ex.: |ρ̄|) quebraria a tabela markdown
        cab = "| " + " | ".join(esc(c) for c in self.colunas) + " |"
        sep = "|" + "|".join("---" for _ in self.colunas) + "|"
        out = [cab, sep]
        for i, l in enumerate(self.linhas):
            cel = [f"**{esc(c)}**" if (i, j) in self.destaque and str(c) not in ("", "—") else esc(c) for j, c in enumerate(l)]
            out.append("| " + " | ".join(cel) + " |")
        return "\n".join(out)