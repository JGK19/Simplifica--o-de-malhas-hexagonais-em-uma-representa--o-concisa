"""Estatistica do artigo (teste de tolerancia, regimes, A/A) e as tabelas que dela saem.

As contas sao as de `analise/` (nenhuma e reescrita aqui); este modulo so as chama com os parametros do artigo,
guarda o resultado em cache e monta tabelas."""
import json
import math
import os
import statistics
import time

from ..analise import aa as AA
from ..analise import teste_tolerancia as T
from .nucleo import CLASSES, NOME, OPS, Tabela, media, milhar, pt

EPS = 0.20
REF_NIVEL = 1          # referencia do L*: o primeiro estagio (43 faces)
L3_MB = 32
PARAM = dict(completo=dict(n_perm=100000, n_boot=10000, n_boot_nivel=5000, aa=dict(n_rep=5000, n_rep_A=300)),
             rapido=dict(n_perm=2000, n_boot=500, n_boot_nivel=300, aa=dict(n_rep=300, n_rep_A=30)))


def _log(m):
    print(time.strftime("%H:%M:%S"), m, flush=True)


def _cache(pasta, nome, f, refazer):
    p = os.path.join(pasta, nome + ".json")
    if os.path.exists(p) and not refazer:
        _log(f"cache: {nome}")
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    t0 = time.time()
    _log(f"calculando {nome} ...")
    r = f()
    os.makedirs(pasta, exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(r, fh, default=str)
    _log(f"  {nome}: {time.time() - t0:.0f} s")
    return json.loads(json.dumps(r, default=str))


def execs_do_regime(execs, reg):
    """copias rasas das execucoes com ns_split/ns_simplify do alvo e do controle trocados pelo regime (frio|quente)"""
    novos = []
    for e in execs:
        ests = []
        for s in e["estagios"]:
            L2 = []
            for l in s.get("lotes") or []:
                nl = dict(l)
                for lado in ("alvo", "controle"):
                    d = dict(l[lado])
                    for op in OPS:
                        d[f"ns_{op}"] = l[lado].get(f"ns_{op}_{reg}")
                    nl[lado] = d
                L2.append(nl)
            ests.append(dict(s, lotes=L2))
        novos.append(dict(e, estagios=ests))
    return novos


def calcula(c, cache, rapido=False, refazer=False, metodo="t"):
    """{'teste': {classe: analisa}, 'regimes': {reg: {classe: analisa}}, 'aa': analisa_aa + calib, 'modo': ...}"""
    P = PARAM["rapido" if rapido else "completo"]
    kw = dict(n_perm=P["n_perm"], n_boot=P["n_boot"], n_boot_nivel=P["n_boot_nivel"])

    def teste():
        return {cl: T.analisa(c.e2[cl], EPS, REF_NIVEL, L3_MB, metodo=metodo, **kw) for cl in c.classes}

    def regimes():
        return {reg: {cl: T.analisa(execs_do_regime(c.e2[cl], reg), EPS, REF_NIVEL, L3_MB, metodo=metodo, **kw) for cl in c.classes}
                for reg in ("frio", "quente")}

    def aa():
        res = AA.analisa_aa(c.aa, EPS, 8, seed=11, **P["aa"])
        sdr, ac1, rbar, n_est = [], [], {}, None
        for cl in c.classes:
            exs = [e for e in c.aa if e["classe"] == cl]
            for op in OPS:
                rs = [T.beta_rho(T.serie(e, op))[1] for e in exs]
                sdr.append(statistics.stdev(rs)); rbar[f"{cl}|{op}"] = media(rs)
                for e in exs:
                    y = [math.log(p["y"]) for p in T.serie(e, op)]
                    n_est = len(y)
                    m = media(y); r = [v - m for v in y]
                    ac1.append(sum(r[i] * r[i + 1] for i in range(len(r) - 1)) / sum(v * v for v in r))
        res["calib"] = dict(sd_rho_medio=media(sdr), sd_rho_min=min(sdr), sd_rho_max=max(sdr), ac1=media(ac1), n_est=n_est, rbar=rbar)
        return res

    modo = "rapido" if rapido else "completo"
    sufixo = "_rapido" if rapido else ""
    out = dict(modo=modo, parametros=dict(P, metodo=metodo, eps=EPS, ref_nivel=REF_NIVEL))
    out["teste"] = _cache(cache, "teste" + sufixo, teste, refazer)
    out["regimes"] = _cache(cache, "regimes" + sufixo, regimes, refazer)
    # o A/A precisa de pelo menos 2 execucoes por classe; sem isso (campanha rapida) as tabelas do A/A saem como "dados nao fornecidos"
    tem_aa = bool(c.aa) and all(sum(1 for e in c.aa if e["classe"] == cl) >= 2 for cl in c.classes)
    out["aa"] = _cache(cache, "aa" + sufixo, aa, refazer) if tem_aa else None
    return out


# ------------------------------------------------------------------ formatacao
def vc(x, nd=3):
    s = f"{x:.{nd}f}"
    if float(s) == 0:
        s = s.lstrip("-")
    return s.replace(".", ",").replace("-", "−")


def pA(p):
    return "≤10⁻⁵" if p <= 1.0001e-5 else (vc(p, 3) if p >= 0.001 else "<10⁻³")


def pB(p):
    return "1,000" if p > 0.9995 else (vc(p, 3) if p >= 0.001 else "<10⁻³")


def leitura(o):
    if not o["B"]["nao_inferior"]:
        return "não"
    return "constante" if o["A"]["p"] >= 0.05 else "dentro da tolerância"


def _linhas(an, classes):
    return [(cl, op, an[cl]["ops"][op]) for cl in classes if cl in an for op in OPS]


def _tab_teste(id, titulo, an, classes, origem, atende, secao):
    lin = []
    for cl, op, o in _linhas(an, classes):
        lin.append([NOME[cl], op, vc(o["B"]["beta_medio"]), vc(o["B"]["ul_t"]), milhar(o["crescimento_max_plausivel_pct"]),
                    vc(o["A"]["rho_medio"], 2), pA(o["A"]["p"]), pB(o["B"]["p_holm"]), leitura(o)])
    return Tabela(id, titulo, ["Classe", "Operação", "β̄", "U", "Cresc. (%)", "ρ̄", "p_assoc", "p_tol", "Leitura"], lin, origem, atende, secao=secao)


def tabelas(c, est):
    """Tabelas de 6.4, 6.5 e 7.3 a partir de `calcula`"""
    TB = []
    T_ = est["teste"]; cls = c.classes
    TB.append(_tab_teste("A7", "Teste de tempo constante (tempo padrão, ε = 20%)", T_, cls,
                         "E2 (8 execuções por classe): β_r de ln Y contra ln N em cada execução; β̄ = média; U = limite superior unilateral (t); "
                         "Cresc. = (N̄máx/N̄mín)^U − 1; ρ̄ = Spearman médio e p_assoc por 10⁵ permutações; p_tol = teste de tolerância, com correção de Holm entre split e simplify.",
                         ["β̄ 0,254–0,298 (complexa) e 0,021–0,044 (demais)", "U 0,257–0,302 e 0,027–0,049", "crescimento plausível de 30% a 1.846%", "ρ̄ 0,63–0,97; p_assoc ≤ 10⁻⁵"], "7.3.1"))
    # E-7.3a e b: por execucao
    lin_b, lin_r = [], []
    for cl, op, o in _linhas(T_, cls):
        b = o["betas"]; rh = o["A"]["rhos"]
        lin_b.append([NOME[cl], op] + [vc(x, 4) for x in b] + [vc(o["B"]["beta_medio"], 4), vc(o["B"]["sd"], 4), vc(o["B"]["ul_t"], 4),
                                                                milhar(o["crescimento_max_plausivel_pct"]), pB(o["B"]["p"]), pB(o["B"]["p_holm"])])
        lin_r.append([NOME[cl], op] + [vc(x, 3) for x in rh] + [vc(o["A"]["rho_medio"], 3), f"[{vc(o['A']['ic95'][0], 2)}; {vc(o['A']['ic95'][1], 2)}]", pA(o["A"]["p"])])
    n = len(next(iter(_linhas(T_, cls)))[2]["betas"])
    TB.append(Tabela("E-7.3a", "β_r em cada execução do E2", ["Classe", "Operação"] + [f"β_{i + 1}" for i in range(n)] + ["β̄", "dp", "U", "Cresc. (%)", "p_tol", "p_tol (Holm)"], lin_b,
                     "E2: inclinação de ln Y sobre ln N, uma por execução (`betas`).", ["dp de β_r entre 0,0022 e 0,0090", "β̄ e U por célula"], secao="7.3"))
    TB.append(Tabela("E-7.3b", "ρ_r de Spearman em cada execução do E2", ["Classe", "Operação"] + [f"ρ_{i + 1}" for i in range(n)] + ["ρ̄", "IC 95% (bootstrap)", "p_assoc"], lin_r,
                     "E2: correlação de postos de Y contra N por execução (`A.rhos`); p por permutação.", ["ρ̄ de 0,63 a 0,97"], secao="7.3"))
    # E-7.3c faixas por grupo
    cx = ("dotted", "slots", "byte")
    grupos = [("chave complexa (Dotted, Slots, Byte)", [(cl, op) for cl in cx for op in OPS]),
              ("demais classes", [(cl, op) for cl in cls if cl not in cx for op in OPS])]
    lin = []
    for nome, itens in grupos:
        os_ = [T_[cl]["ops"][op] for cl, op in itens if cl in T_]
        for lab, f, nd in (("β̄", lambda o: o["B"]["beta_medio"], 3), ("U", lambda o: o["B"]["ul_t"], 3), ("Cresc. (%)", lambda o: o["crescimento_max_plausivel_pct"], 0)):
            v = [f(o) for o in os_]
            lin.append([nome, lab, pt(min(v), nd), pt(max(v), nd)])
    TB.append(Tabela("E-7.3c", "Faixas por grupo de implementações", ["Grupo", "Quantidade", "Mínimo", "Máximo"], lin, "Mínimo e máximo das células de E-7.3a em cada grupo.",
                     ["crescimento plausível 1.149%–1.846% (complexa) e 30%–61% (demais)"], secao="7.3"))
    # regimes
    TB.append(_tab_teste("E-7.3d", "Teste de tempo constante com cache fria", est["regimes"]["frio"], cls, "E2: mesma análise de A7 sobre `ns_<op>_frio` (primeiro acesso, cache expulsa).",
                         ["nenhuma combinação aprova; Cresc. de 45% a 2.069%"], "7.3.2"))
    TB.append(_tab_teste("E-7.3e", "Teste de tempo constante com cache quente", est["regimes"]["quente"], cls, "E2: mesma análise de A7 sobre `ns_<op>_quente` (segundo acesso).",
                         ["simplify de IntKey/FloatKey e split de Numba constantes", "simplify de Numba dentro da tolerância"], "7.3.2"))
    lin = []
    for cl, op, o in _linhas(est["regimes"]["frio"], cls):
        q = est["regimes"]["quente"][cl]["ops"][op]
        lin.append([NOME[cl], op, vc(o["B"]["beta_medio"]), vc(q["B"]["beta_medio"]), vc(o["B"]["beta_medio"] - q["B"]["beta_medio"])])
    TB.append(Tabela("E-7.3f", "β̄ frio e quente", ["Classe", "Operação", "β̄ frio", "β̄ quente", "frio − quente"], lin, "E-7.3d e E-7.3e.",
                     ["β̄ de 0,253 a 0,306 (complexa); frio maior que quente nas oito combinações restantes"], secao="7.3"))
    # E-7.3g sequencia de hipoteses (L*)
    N = c.N()
    for op in OPS:
        cab = ["Estágio", "N"] + [NOME[x] for x in cls]
        lin = []
        L0 = {cl: {x["estagio"]: x for x in T_[cl]["ops"][op]["nivel"]["linhas"]} for cl in cls}
        for t in range(1, c.n_estagios):
            row = [str(t + 1), milhar(N[t])]
            for cl in cls:
                x = L0[cl].get(t)
                row.append("—" if not x else vc(x["ul95"], 2) + (" ✓" if x["aceito"] else " ✗"))
            lin.append(row)
        TB.append(Tabela(f"E-7.3g-{op}", f"{op}: limite superior de q = Y/Y(43) por estágio (✓ aceito dentro de 1+ε = 1,20, ✗ rejeitado)", cab, lin,
                         "E2: razão de Y de cada estágio ao de 43 faces; limite superior do bootstrap (95%); sequência de hipóteses de cima para baixo.",
                         ["L* de cada combinação"], secao="7.3"))
    # E-7.3h L* e E-7.3i mudancas (A9)
    sal = lambda x: ("+" if x >= 0 else "−") + f"{abs(x):.0f}%"
    lin_L, lin_m, lin_9 = [], [], []
    for cl, op, o in _linhas(T_, cls):
        m = o["mudanca"]; Li = o["nivel"]["L_estrela"]; todos = bool(o["nivel"].get("todos_aceitos"))
        NL = m["N_medio"][Li]
        rej = [x for x in o["nivel"]["linhas"] if not x["aceito"]]
        lin_L.append([NOME[cl], op, milhar(NL) + (" (todos)" if todos else ""), milhar(m["N_medio"][rej[0]["estagio"]]) if rej else "—"])
        ns = m.get("N_na_mudanca", []); sa = m.get("saltos_pct", [])
        lin_m.append([NOME[cl], op, str(len(ns))] + [x for k in range(2) for x in ((milhar(ns[k]), sal(sa[k])) if len(ns) > k else ("—", "—"))]
                     + [pt((1 + sa[0] / 100) * (1 + sa[1] / 100), 2) if len(sa) > 1 else "—"])
        lin_9.append([NOME[cl], op, milhar(NL) + (" (todos)" if todos else "")] + [x for k in range(2) for x in ((milhar(ns[k]), sal(sa[k])) if len(ns) > k else ("—", "—"))])
    TB.append(Tabela("A9", "L* e pontos de mudança de nível (tempo padrão, ε = 20%)", ["Classe", "Operação", "L*", "1ª mud.: faces", "Salto", "2ª mud.: faces", "Salto"], lin_9,
                     "E2: L* pela sequência de hipóteses (referência: 43 faces); pontos de mudança por programação dinâmica (critério de Schwarz); Salto: variação do nível médio de Y em relação ao trecho anterior.",
                     ["L* de cada combinação", "mudanças de nível e saltos"], secao="7.3.3"))
    TB.append(Tabela("E-7.3h", "L* e primeiro estágio rejeitado", ["Classe", "Operação", "L* (faces)", "Primeiro tamanho rejeitado"], lin_L,
                     "E-7.3g: último estágio aceito e primeiro rejeitado.", ["L* de 8.313 (Dotted), 2.103 (Slots e Byte) ..."], secao="7.3"))
    TB.append(Tabela("E-7.3i", "Mudanças de nível e razão entre o último e o primeiro trecho",
                     ["Classe", "Operação", "Nº de mudanças", "1ª: faces", "1ª: salto", "2ª: faces", "2ª: salto", "Último/primeiro trecho"], lin_m,
                     "E2: `mudanca.N_na_mudanca`, `saltos_pct`; razão = (1+salto₁)(1+salto₂).", ["IntKey simplify 1,19; FloatKey simplify 1,28", "saltos +160% a +387% (complexa)"], secao="7.3"))
    TB += _tabelas_aa(c, est)
    return TB


def _tabelas_aa(c, est):
    TB = []
    if not est.get("aa"):
        return TB
    aa = est["aa"]; cel = aa["celulas"]; cal = aa["calib"]
    chaves = [f"{cl}|isolado|{op}" for cl in c.classes for op in OPS if f"{cl}|isolado|{op}" in cel]
    nome = lambda k: (NOME[k.split("|")[0]], k.split("|")[2])
    lin_a = [list(nome(k)) + [str(cel[k]["n_exec"]), vc(cel[k]["beta_medio"], 4), vc(cel[k]["beta_sd"], 4), vc(min(cel[k]["betas"]), 4), vc(max(cel[k]["betas"]), 4)] for k in chaves]
    TB.append(Tabela("E-6.5a", "A/A: β_r por célula", ["Classe", "Operação", "Execuções", "β̄", "dp", "mínimo", "máximo"], lin_a, "A/A (`aa_*_isolado.json`, 30 execuções): β_r de ln Y contra ln N, controle contra controle.",
                     ["média de β_r entre −0,0018 e 0,0015; dp entre 0,0037 e 0,0074"], secao="6.5"))
    lin_b = [list(nome(k)) + [vc(cel[k]["W"], 3), vc(cel[k]["p_shapiro"], 3), vc(cel[k]["p_shapiro_holm"], 2), "sim" if cel[k]["normalidade_rejeitada"] else "não"] for k in chaves]
    TB.append(Tabela("E-6.5b", "A/A: normalidade de β_r (Shapiro–Wilk)", ["Classe", "Operação", "W", "p", "p (Holm, 14)", "Rejeita normalidade?"], lin_b, "A/A: Shapiro–Wilk sobre os 30 β_r da célula.",
                     ["W entre 0,919 e 0,983; p corrigido entre 0,35 e 1,00; nenhuma rejeição"], secao="6.5"))
    lin_c = [list(nome(k)) + [vc(cel[k]["rho_medio"], 3), vc(cel[k]["p_A_conjunto"], 3), vc(cel[k]["p_A_holm"], 2), vc(abs(cal["rbar"][f"{k.split('|')[0]}|{k.split('|')[2]}"]), 3)] for k in chaves]
    lin_c.append(["Calibração", "", "", "", "", f"dp de ρ_r médio {vc(cal['sd_rho_medio'], 3)} (esperado 0,333); autocorr. lag 1 de ln Y {vc(cal['ac1'], 3)} (esperado −0,100)"])
    TB.append(Tabela("E-6.5c", "A/A: associação entre Y e N", ["Classe", "Operação", "ρ̄", "p conjunto", "p (Holm)", "|ρ̄| por execução"], lin_c,
                     "A/A: teste de associação por permutação; calibração: desvio-padrão de ρ_r entre execuções e autocorrelação de lag 1 de ln Y.",
                     ["p corrigido = 1,00 nas 14; dp de ρ_r 0,351; autocorrelação −0,083"], secao="6.5"))
    lin_d = [list(nome(k)) + [vc(abs(cel[k]["rho_medio"]), 3), vc(100 * cel[k]["tamanho_A"], 1)] for k in chaves]
    TB.append(Tabela("E-6.5d", "A/A: taxa de falso positivo do teste de associação com 8 execuções", ["Classe", "Operação", "|ρ̄| observado", "Falso positivo (%)"], lin_d,
                     "A/A: reamostragem de 8 das 30 execuções (semente 11); nominal 5%.", ["taxas de 2,7% a 18,7%; mais de 5% em oito de 14"], secao="6.5"))
    lin_e = [list(nome(k)) + [vc(cel[k]["delta_min"], 4), vc(cel[k]["eps_min_pct"], 1), vc(100 * cel[k]["tamanho_B"], 1), vc(cel[k]["razao_eps_sobre_piso"], 1)] for k in chaves]
    TB.append(Tabela("E-6.5e", "A/A: piso de ε e aprovação com ε = 20%", ["Classe", "Operação", "δ mínimo", "ε mínimo (%)", "Aprovação com ε = 20% (%)", "20% / ε mínimo"], lin_e,
                     "A/A: menor ε com que o teste aprova o controle; aprovação nos 5.000 sorteios.", ["ε_min entre 3,7% e 7,3%; 20% = 2,7× o maior piso"], secao="6.5"))
    v0 = cel[chaves[0]]
    lin_f = [["N̄mín / N̄máx do A/A", f"{milhar(v0['Nmin'])} / {milhar(v0['Nmax'])}"], ["ln N̄máx / ln N̄mín", pt(math.log(v0["Nmax"]) / math.log(v0["Nmin"]), 2)],
             ["δ do A/A", vc(v0["delta"], 4)], ["δ da alternativa ∝ ln N", vc(v0["delta_log"], 4)], ["ε da alternativa (%)", pt(v0["eps_log_pct"], 0)],
             ["alternativa / ε escolhido", pt(v0["razao_log_sobre_eps"], 1)]]
    TB.append(Tabela("E-6.5f", "Alternativa de crescimento proporcional a ln N", ["Quantidade", "Valor"], lin_f, "Conta a partir de N̄mín e N̄máx do A/A.", ["ln N̄máx/ln N̄mín = 3,48; ≈ 248%; β ≈ 0,134"], secao="6.5"))
    # E-6.4b delta
    T_ = est["teste"]
    o = T_[c.classes[0]]["ops"]["split"]
    lin = [["N̄mín", milhar(o["Nmin"])], ["N̄máx", milhar(o["Nmax"])], ["ε", "0,20"], ["δ = ln(1+ε)/ln(N̄máx/N̄mín)", vc(o["delta"], 4)]]
    TB.insert(0, Tabela("E-6.4b", "Margem δ do teste de tolerância", ["Quantidade", "Valor"], lin, "E2 (execuções de tempo) e ε escolhido.", ["δ ≈ 0,0186"], secao="6.4"))
    return TB