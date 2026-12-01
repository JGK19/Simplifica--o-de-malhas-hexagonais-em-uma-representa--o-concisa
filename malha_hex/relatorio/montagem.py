"""Reune as tabelas e escreve os dois relatorios (curto e longo) em markdown."""
import os
import time

from . import agrega, aritmetica, catalogo, chaves, corretude, estatistica, explicacoes, extras, figuras
from .dados import Campanha, le_chaves, le_corretude

APENDICE = """## Apêndice. Números do artigo que não vêm dos dados desta campanha

Estes números não têm tabela de evidência porque não saem de medição; para cada um, a origem.

1. **Citados da literatura**: os 72 bits (9 bytes) por face e a razão de 0,25 referência por face da representação de de Figueiredo; as 14 subdivisões e o mapa de 16385² amostras (Sußner et al.); as malhas de 200 a 300 mil triângulos por quadro; as 12 a 15 instâncias de Angriman et al. (a escolha de 10⁵ permutações é decisão do projeto).
2. **Aritmética sobre larguras e escalas**: ver as tabelas E-4c, E-4f e E-6.2c, que mostram a conta.
3. **Ambiente**: o tamanho da cache L3 não é gravado pela campanha; o relatório não o reproduz (tabela E-6.3b mostra o que foi gravado).
4. **Teoria**: as demonstrações da Seção 5 e a equivalência entre normalidade e teste t não têm dados.
5. **Número de execuções de corretude e E4**: vêm de arquivos próprios (`--corretude`, `--chaves`); se o arquivo não foi fornecido, as tabelas correspondentes aparecem como \"dados não fornecidos\".
"""


def reune(dados, corretude_dir=None, chaves_arq=None, cache=None, rapido=False, refazer=False, log=print):
    c = Campanha(dados)
    cache = cache or os.path.join(dados, "relatorio", "_cache")
    est = estatistica.calcula(c, cache, rapido=rapido, refazer=refazer)
    TB = {}
    for t in agrega.tabelas_basicas(c) + estatistica.tabelas(c, est) + extras.tabelas(c) + aritmetica.tabelas(c):
        TB[t.id] = t
    TB["A1"] = aritmetica.tabela1(c)
    F2 = le_corretude(corretude_dir) if corretude_dir else {}
    for t in corretude.tabelas(F2):
        TB[t.id] = t
    E4 = le_chaves(chaves_arq)
    for t in chaves.tabelas(E4, os.path.basename(chaves_arq) if chaves_arq else ""):
        TB[t.id] = t
    return c, est, TB, dict(corretude=corretude_dir, chaves=chaves_arq, F2=F2)


def _cab(c, est, fontes, titulo):
    P = est["parametros"]
    return [f"# {titulo}", "",
            f"Gerado em {time.strftime('%d/%m/%Y %H:%M')} a partir de `{c.pasta}` (campanha `{c.config.get('tag')}`, CPython {str(c.ambiente.get('python', '')).split()[0]}).",
            f"Modo da estatística: **{est['modo']}** (permutações {P['n_perm']:,}; bootstrap {P['n_boot']:,}; ε = {P['eps']}).".replace(",", "."),
            f"Corretude: `{fontes['corretude'] or 'não fornecida'}`. E4 (chaves): `{fontes['chaves'] or 'não fornecido'}`.", ""]


def _bloco(t, TB_ids=None):
    out = [f"### {t.id}. {t.titulo}", "", explicacoes.md(t.id), "", f"**Origem dos dados:** {t.origem}", ""]
    if t.atende:
        out += ["**Informações do artigo que esta tabela permite verificar:** " + "; ".join(t.atende), ""]
    out += [t.md(), ""]
    for n in t.notas:
        out.append(f"> {n}")
    return out + [""]


def _fig(id_, pasta_fig, arquivo, rel):
    return [f"### {id_}. {catalogo.TITULO_FIG[id_]}", "", explicacoes.md(id_), "", f"![{catalogo.TITULO_FIG[id_]}]({rel}/{arquivo})", ""]


def gera_figuras(c, est, saida):
    pasta = os.path.join(saida, "figuras")
    try:
        return dict(A4=figuras.tempo_vs_N(c, pasta), A6=figuras.limite_beta(c, est, pasta), A11=figuras.memoria_total(c, pasta), A12=figuras.razoes_vs_N(c, pasta))
    except ImportError:
        return {}


def escreve(c, est, TB, fontes, saida, quais=("curto", "longo")):
    os.makedirs(saida, exist_ok=True)
    figs = gera_figuras(c, est, saida)
    faltam = []
    saidas = []

    vistos = set()

    def item(id_, tipo):
        if id_ in vistos:
            return [f"### {id_}", "", f"*(já apresentada acima: ver {id_})*", ""]
        vistos.add(id_)
        if tipo == "figura" or id_ in catalogo.FIGURAS:
            if id_ in figs:
                return _fig(id_, None, figs[id_], "figuras")
            return [f"### {id_}. {catalogo.TITULO_FIG[id_]}", "", "*(figura não gerada: matplotlib não está instalado)*", ""]
        if id_ in TB:
            return _bloco(TB[id_])
        faltam.append(id_)
        return [f"### {id_}", "", "*(dados não fornecidos para esta tabela)*", ""]

    if "curto" in quais:
        L = _cab(c, est, fontes, "Relatório curto: tabelas e figuras do artigo, na ordem em que aparecem")
        L += ["Cada item traz de qual experimento vem, o que é cada coluna e como ler.", ""]
        for id_, tipo in catalogo.CURTO:
            if id_ in catalogo.LEGENDA_CURTO:
                L += [f"*Artigo: {catalogo.LEGENDA_CURTO[id_]}*", ""]
            L += item(id_, tipo)
        p = os.path.join(saida, "relatorio_curto.md")
        open(p, "w", encoding="utf-8").write("\n".join(L))
        saidas.append(p)
    if "longo" in quais:
        vistos.clear()
        L = _cab(c, est, fontes, "Relatório longo: tabelas e figuras do artigo e tabelas de verificação dos números do texto")
        L += ["Para cada informação numérica do artigo há uma tabela com os valores de cada implementação em função do tamanho N = |F| (ou por implementação, quando a informação não depende de N). "
              "Os itens **A…** são as tabelas e figuras do artigo; os itens **E-…** são as tabelas de evidência. Cada item diz de que experimento vem, o que é cada coluna e quais informações do artigo ele permite verificar.", ""]
        L += ["## Índice", ""]
        for sec, tit, ids in catalogo.LONGO:
            L.append(f"- [{tit}](#{sec.replace('.', '')}) — " + ", ".join(ids))
        L += ["- [Apêndice](#apendice)", ""]
        for sec, tit, ids in catalogo.LONGO:
            L += [f'<a id="{sec.replace(".", "")}"></a>', "", f"## {tit}", ""]
            for id_ in ids:
                L += item(id_, "figura" if id_ in catalogo.FIGURAS else "tabela")
        L += ['<a id="apendice"></a>', "", APENDICE]
        p = os.path.join(saida, "relatorio_longo.md")
        open(p, "w", encoding="utf-8").write("\n".join(L))
        saidas.append(p)
    return saidas, sorted(set(faltam))