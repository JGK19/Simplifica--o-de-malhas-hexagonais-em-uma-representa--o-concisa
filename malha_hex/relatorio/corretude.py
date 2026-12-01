"""Tabelas da verificacao de corretude (Secoes 4 e 7.1) a partir dos oito arquivos da corretude."""
from collections import Counter, defaultdict

from .nucleo import CLASSES, NOME, Tabela, milhar, pt

TIPOS = (("A", "fuzz comum"), ("B", "refino parcial"), ("C", "refino em foco"), ("D", "refino uniforme"))


def matriz(rs, camada="GC"):
    """Counter {(tipo, deveria, aceitou): n}; tipo h = hexagono, b = semi de borda"""
    c = Counter()
    for r in rs:
        for k, n in r["matriz"].items():
            cam, tipo, dev, ac = k.split("/")
            if cam == camada:
                c[(tipo, int(dev.split("=")[1]), int(ac.split("=")[1]))] += n
    return c


def soma(rs, chave):
    return sum(r["contagens"].get(chave, 0) for r in rs)


def _por_classe(rs):
    por = defaultdict(list)
    for r in rs:
        por[r["params"]["nome"]].append(r)
    return por


def _lin(rs):
    m = matriz(rs, "GC"); g = matriz(rs, "G")
    return dict(n=len(rs), cons=soma(rs, "consultas"), seg=m[("h", 0, 1)] + m[("b", 0, 1)], inc=m[("h", 1, 0)] + m[("b", 1, 0)],
                dif=soma(rs, "resultado_diferente"), viol=soma(rs, "violacoes_checker"), verif=soma(rs, "verificacoes_checker"),
                pol=g[("h", 1, 0)] + g[("b", 1, 0)], rec=sum(x for k, x in m.items() if k[1] == 0),
                rb=[r["params"].get("retorna_base") for r in rs])


def tabelas(F2):
    """F2: {A..H: dados ou None}. Devolve a lista de Tabela possiveis com os dados presentes."""
    TB = []
    ex = {k: F2.get(k) for k, _ in TIPOS}
    ex = {k: v for k, v in ex.items() if v}
    if ex:
        mt = Counter()
        for rs in ex.values():
            mt.update(matriz(rs, "GC"))
        cons = sum(soma(rs, "consultas") for rs in ex.values())
        lin = [["Hexágono", "aceita", milhar(mt[("h", 1, 1)]), milhar(mt[("h", 1, 0)])], ["", "recusa", milhar(mt[("h", 0, 1)]), milhar(mt[("h", 0, 0)])],
               ["Semi de borda", "aceita", milhar(mt[("b", 1, 1)]), milhar(mt[("b", 1, 0)])], ["", "recusa", milhar(mt[("b", 0, 1)]), milhar(mt[("b", 0, 0)])]]
        TB.append(Tabela("A3", f"Matriz de confusão das implementações contra o oráculo ({milhar(cons)} consultas dos quatro tipos de refino)", ["Alvo", "Oráculo", "Classe aceita", "Classe recusa"], lin,
                         "Corretude A–D, camada GC (geometria e contador): `matriz` de cada execução, somada. Fora da diagonal: falhas de segurança (oráculo recusa, classe aceita) e incompletudes (oráculo aceita, classe recusa).",
                         ["2.217.248 consultas; nenhuma falha de segurança nem incompletude"], secao="7.1"))
        lin = []
        for k, nome in TIPOS:
            if k not in ex:
                continue
            por = _por_classe(ex[k])
            for cl in CLASSES:
                if cl in por:
                    d = _lin(por[cl])
                    lin.append([nome, NOME[cl], milhar(d["n"]), milhar(d["cons"]), milhar(d["rec"]), milhar(d["seg"]), milhar(d["inc"]), milhar(d["dif"])])
            d = _lin(ex[k])
            lin.append([nome, "todas", milhar(d["n"]), milhar(d["cons"]), milhar(d["rec"]), milhar(d["seg"]), milhar(d["inc"]), milhar(d["dif"])])
        TB.append(Tabela("E-7.1a", "Consultas por tipo de refino e classe", ["Tipo de refino", "Classe", "Execuções", "Consultas", "Recusadas pelo oráculo", "Falhas de segurança", "Incompletudes", "Resultado diferente da fusão do oráculo"], lin,
                         "Corretude A–D, camada GC; recusadas = consultas com `deveria=0`.", ["2.217.248 consultas", "nenhum resultado diferente da fusão do oráculo"], secao="7.1"))
        lin = []
        for k, nome in TIPOS:
            if k not in ex:
                continue
            d = _lin(ex[k]); rb = [x for x in d["rb"] if x is not None]
            lin.append([nome, milhar(d["verif"]), milhar(d["viol"]), f"{sum(1 for x in rb if x)} de {len(rb)}" if rb else "—", milhar(d["pol"])])
        soma_col = lambda j: milhar(sum(int(r[j].replace(".", "")) for r in lin))
        lin.append(["Total", soma_col(1), soma_col(2), "", soma_col(4)])
        TB.append(Tabela("E-7.1b", "Verificador global, desfazer e fusões que a geometria permite e o contador recusa", ["Tipo de refino", "Verificações do verificador global", "Violações", "Execuções que voltaram à base", "Fusões geometricamente válidas recusadas (camada G)"], lin,
                         "Corretude A–D: `verificacoes_checker`, `violacoes_checker`, `params.retorna_base`; camada G da matriz.",
                         ["10.005 verificações sem violação", "desfazer devolveu a malha inicial em 750 execuções", "172.223 fusões recusadas pelo contador e pela regra"], secao="7.1"))
    if ex.get("D"):
        por = _por_classe(ex["D"])
        lin = []
        for cl in CLASSES:
            if cl in por:
                d = _lin(por[cl])
                lin.append([NOME[cl], milhar(d["cons"]), milhar(d["rec"]), milhar(soma(por[cl], "refines")), milhar(sum(r["params"].get("aceitos", 0) for r in por[cl])),
                            milhar(sum(r["params"].get("faces_finais", 0) for r in por[cl]))])
        TB.append(Tabela("E-7.1e", "Refino uniforme: consultas, recusadas, refinos e aceitos por classe", ["Classe", "Consultas", "Recusadas", "Refinos", "Fusões aceitas", "Soma das faces finais"], lin,
                         "Corretude D (refino uniforme).", ["Sorted e Numba: 171.549 consultas e 45.648 recusadas; as outras cinco: 167.942 e 42.041; refinos, aceitas e malha final iguais"], secao="7.1"))
    if F2.get("G"):
        lin = []
        for r in sorted(F2["G"], key=lambda r: r["n_estados"]):
            m = matriz([r], "GC")
            dv = m[("h", 0, 1)] + m[("b", 0, 1)] + m[("h", 1, 0)] + m[("b", 1, 0)]
            lin.append([NOME.get(r["params"]["nome"], r["params"]["nome"]), f"{r['params'].get('N', '')}/{r['params'].get('R', '')}", milhar(r["n_estados"]), "sim" if r.get("completo") else "não",
                        milhar(r["contagens"].get("consultas", 0)), milhar(dv), milhar(r["contagens"].get("geo_ok_contador_recusa", 0))])
        TB.append(Tabela("E-4a", "Enumeração exaustiva da menor malha", ["Classe", "N/R", "Estados alcançáveis", "Enumeração completa?", "Consultas ao simplify", "Divergências", "Geometricamente válidos recusados pela regra"], lin,
                         "Corretude G: `n_estados`, `contagens.consultas`, `contagens.geo_ok_contador_recusa`, matriz GC.", ["8.321 estados; 156.834 consultas sem divergência; 6.168 simplify válidos recusados"], secao="4"))
    if F2.get("F"):
        gr = defaultdict(list)
        for x in F2["F"]:
            for l in x["linhas"]:
                gr[(x["familia"], x["mutante"] or "real")].append(l)
        nomes = dict(uniforme="uniforme", parcial="parcial", balanceado="balanceada", foco="foco", foco_sem_balanco="foco sem balanceamento")
        lin = []
        for f in ("uniforme", "parcial", "balanceado", "foco", "foco_sem_balanco"):
            a, b = gr[(f, "real")], gr[(f, "on_lattice_true")]
            lin.append([nomes[f], str(len(a)), f"{sum(1 for l in a if l['retorna_base'])} de {len(a)}", f"{sum(1 for l in b if l['retorna_base'])} de {len(b)}"])
        tb = Tabela("E-4b", "Ablação da regra de rede: volta à base com a regra e com Λ substituído por um predicado verdadeiro", ["Família de estados", "Execuções", "Com a regra", "Sem a regra (Λ verdadeiro)"], lin,
                    "Corretude F: `linhas[].retorna_base` das execuções reais e do mutante `on_lattice_true`.", ["60 de 60 com a regra", "sem a regra: 40, 41, 7, 47 e 49 de 60"], secao="4")
        tb.destaque = {(i, 3) for i in range(len(lin))}
        TB.append(tb)
    return TB