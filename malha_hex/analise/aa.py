"""
aa.py -- analise do A/A do controle. Python puro (sem numpy/scipy).

Entrada: JSONs de aa_controle.py (aa_<classe>_<tag>_x<k>_<modo>.json). Para cada (classe, modo, operacao):
  1. beta_r de cada execucao (Y = falso-alvo/controle contra ln N, os rotulos N do desenho real);
  2. normalidade de beta_r: Shapiro-Wilk (Royston 1995), assimetria e curtose; Holm sobre todas as celulas;
  3. tamanho do teste: fracao de experimentos simulados de R execucoes (reamostragem com reposicao das execucoes do A/A) em que o teste B (t) declara
     nao-inferioridade com o epsilon dado (deve ser >= 0,90) e fracao em que o teste A (associacao) rejeita (~0,05);
  4. piso de epsilon: menor delta tal que o teste B passa em >= 90% dos experimentos de R execucoes quando a
     verdade e plana (quantil 0,90 do limite superior de 95%); eps_min = exp(delta_min ln(Nmax/Nmin)) - 1;
  5. contaminacao (so se o O(1) for confirmado): beta do controle nas execucoes do E2 (--e2 PASTA_E2), contra zero (t de uma amostra),
     ou, se o modo 'ao_lado' foi rodado, diferenca entre 'ao_lado' e 'isolado' (Welch). O modo ao_lado NAO e rodado por padrao.
Tambem informa o epsilon de uma carga O(log N) na mesma faixa, para a comparacao com o epsilon escolhido.

Uso:  python -m malha_hex.analise.aa --dados PASTA --eps 0.20 --R 16 [--saida DIR] [--n_rep 5000] [--e2 PASTA_E2]
Saida: DIR/aa_resultados.json e DIR/AA_RESULTADOS.md
"""
import argparse
import glob
import json
import math
import os
import random
import statistics

from malha_hex.analise import teste_tolerancia as A

OPS = A.OPS


# ----------------------------------------------------------------------------------------- normal / Shapiro-Wilk
def pnorm(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def qnorm(p):
    """Inversa da normal padrao (Acklam, refinada por um passo de Halley)."""
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    if p < 0.02425:
        q = math.sqrt(-2 * math.log(p))
        x = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    elif p > 1 - 0.02425:
        q = math.sqrt(-2 * math.log(1 - p))
        x = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    else:
        q = p - 0.5; r = q * q
        x = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)
    e = pnorm(x) - p
    u = e * math.sqrt(2 * math.pi) * math.exp(x * x / 2)
    return x - u / (1 + x * u / 2)


def _poly(cc, x):
    return sum(c * x ** j for j, c in enumerate(cc))


_C1 = [0.0, 0.221157, -0.147981, -2.07119, 4.434685, -2.706056]
_C2 = [0.0, 0.042981, -0.293762, -1.752461, 5.682633, -3.582633]
_C3 = [0.544, -0.39978, 0.025054, -6.714e-4]
_C4 = [1.3822, -0.77857, 0.062767, -0.0020322]
_C5 = [-1.5861, -0.31082, -0.083751, 0.0038915]
_C6 = [-0.4803, -0.082676, 0.0030302]


def shapiro_wilk(x):
    """Teste de Shapiro-Wilk, algoritmo AS R94 (Royston 1995), 3 <= n <= 5000. Devolve (W, p)."""
    x = sorted(x)
    n = len(x)
    if n < 3:
        raise ValueError("Shapiro-Wilk exige n >= 3")
    nn2 = n // 2
    a = [0.0] * (nn2 + 1)
    if n == 3:
        a[1] = math.sqrt(0.5)
    else:
        an25 = n + 0.25
        m = [0.0] + [qnorm((i - 0.375) / an25) for i in range(1, nn2 + 1)]
        summ2 = 2 * sum(v * v for v in m)
        ssumm2 = math.sqrt(summ2)
        rsn = 1 / math.sqrt(n)
        a1 = _poly(_C1, rsn) - m[1] / ssumm2
        if n > 5:
            i1 = 3
            a2 = -m[2] / ssumm2 + _poly(_C2, rsn)
            fac = math.sqrt((summ2 - 2 * m[1] ** 2 - 2 * m[2] ** 2) / (1 - 2 * a1 ** 2 - 2 * a2 ** 2))
            a[2] = a2
        else:
            i1 = 2
            fac = math.sqrt((summ2 - 2 * m[1] ** 2) / (1 - 2 * a1 ** 2))
        a[1] = a1
        for i in range(i1, nn2 + 1):
            a[i] = -m[i] / fac
    media = sum(x) / n
    ssq = sum((v - media) ** 2 for v in x)
    if ssq == 0:
        return 1.0, 1.0
    b = sum(a[i] * (x[n - i] - x[i - 1]) for i in range(1, nn2 + 1))
    w = min(b * b / ssq, 1.0)
    if n == 3:
        pi6 = 6 / math.pi
        stqr = math.asin(math.sqrt(0.75))
        p = pi6 * (math.asin(math.sqrt(w)) - stqr)
        return w, min(max(p, 0.0), 1.0)
    y = math.log(1 - w) if w < 1 else -40.0
    xx = math.log(n)
    if n <= 11:
        gamma = -2.273 + 0.459 * n
        if y >= gamma:
            return w, 1e-99
        y = -math.log(gamma - y)
        mu = _poly(_C3, n); sg = math.exp(_poly(_C4, n))
    else:
        mu = _poly(_C5, xx); sg = math.exp(_poly(_C6, xx))
    return w, 1 - pnorm((y - mu) / sg)


def assimetria_curtose(v):
    n = len(v); m = sum(v) / n
    m2 = sum((x - m) ** 2 for x in v) / n
    m3 = sum((x - m) ** 3 for x in v) / n
    m4 = sum((x - m) ** 4 for x in v) / n
    return m3 / m2 ** 1.5, m4 / m2 ** 2 - 3


# ----------------------------------------------------------------------------------------- carga
def carrega_aa(pasta, modo=None, classe=None):
    grupos = {}
    for arq in A.achar(pasta, "aa_*.json"):
        with open(arq, encoding="utf-8") as f:
            d = json.load(f)["dados"]
        cfg = d["meta"]["config"]
        if (modo and cfg["aa_modo"] != modo) or (classe and cfg["classe"] != classe):
            continue
        grupos[arq] = dict(classe=cfg["classe"], modo=cfg["aa_modo"], tag=cfg.get("tag", ""), exec=cfg["exec_id"],
                           ordem="sub", estagios=sorted(d["estagios"], key=lambda s: s["estagio"]),
                           parcial=d["meta"]["parcial"], arquivo=arq)
    return list(grupos.values())


def controle_de_e2(pasta, classe=None):
    """Execucoes do E2 reescritas de modo que a serie analisada seja o tempo do CONTROLE (medido ao lado da malha grande
    em crescimento): alvo := controle, controle := 1. beta_r dessa serie e a deriva do controle com o tamanho da malha grande."""
    out = []
    for e in A.carrega_e2(pasta, classe):
        if e["ordem"] != "sub":
            continue
        novo = dict(e, modo="e2_controle", estagios=[])
        for s in e["estagios"]:
            if not s.get("lotes"):
                continue
            s2 = dict(s)
            s2["lotes"] = [dict(alvo=l["controle"], controle=dict(ns_split=1.0, ns_simplify=1.0, ok=True)) for l in s["lotes"]]
            novo["estagios"].append(s2)
        out.append(novo)
    return out


# ----------------------------------------------------------------------------------------- analise por celula
def welch(a, b):
    na, nb = len(a), len(b)
    ma, mb = sum(a) / na, sum(b) / nb
    va, vb = statistics.variance(a), statistics.variance(b)
    se = math.sqrt(va / na + vb / nb)
    if se == 0:
        return dict(dif=mb - ma, t=float("nan"), gl=float("nan"), p=1.0)
    t = (mb - ma) / se
    gl = (va / na + vb / nb) ** 2 / ((va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1))
    return dict(dif=mb - ma, t=t, gl=gl, p=2 * (1 - A.t_cdf(abs(t), gl)))


def delta_log(Nmin, Nmax):
    """beta equivalente a um custo c*ln N (O(log N)) entre Nmin e Nmax: crescimento total ln(Nmax)/ln(Nmin)."""
    g = math.log(Nmax) / math.log(Nmin)
    return math.log(g) / math.log(Nmax / Nmin), g - 1


def celula(execs, op, eps, R, n_rep, n_rep_A, seed):
    series = [A.serie(e, op) for e in execs]
    series = [s for s in series if len(s) >= 3]
    betas = [A.beta_rho(s)[0] for s in series]
    n = len(betas)
    Nmin = statistics.mean([s[0]["N"] for s in series]); Nmax = statistics.mean([s[-1]["N"] for s in series])
    delta = A.delta_de(eps, Nmin, Nmax)
    L = math.log(Nmax / Nmin)
    rng = random.Random(seed)
    W, pW = shapiro_wilk(betas)
    sk, ku = assimetria_curtose(betas)
    # experimentos simulados de R execucoes: reamostragem COM reposicao das n execucoes do A/A (sem reposicao a
    # variancia da media seria subestimada pelo fator (1 - R/n), e com R = n todos os experimentos seriam iguais)
    def amostra():
        return [betas[rng.randrange(n)] for _ in range(R)]
    uls, passa = [], 0
    tq = A.t_quantil(1 - A.ALFA, R - 1)
    for _ in range(n_rep):
        b = amostra()
        m = sum(b) / R; se = statistics.stdev(b) / math.sqrt(R)
        ul = m + tq * se
        uls.append(ul)
        passa += ul < delta
    delta_min = A.quantil(uls, 0.90)
    # teste A: fracao dos experimentos simulados em que a associacao N-tempo e significativa (permutacao, poucas permutacoes)
    A_full = A.teste_A(series, n_perm=20000, n_boot=200, seed=seed)
    rej = 0
    for _ in range(n_rep_A):
        idx = [rng.randrange(n) for _ in range(R)]
        rej += A.teste_A([series[i] for i in idx], n_perm=499, n_boot=1, seed=rng.randrange(10 ** 9))["p"] < A.ALFA
    d_log, c_log = delta_log(Nmin, Nmax)
    return dict(n_exec=n, R=R, Nmin=Nmin, Nmax=Nmax, betas=betas, beta_medio=sum(betas) / n,
                beta_sd=statistics.stdev(betas), W=W, p_shapiro=pW, assimetria=sk, curtose_excesso=ku,
                eps=eps, delta=delta, tamanho_B=passa / n_rep, tamanho_A=rej / n_rep_A, p_A_conjunto=A_full["p"],
                rho_medio=A_full["rho_medio"],
                delta_min=delta_min, eps_min_pct=100 * (math.exp(delta_min * L) - 1),
                eps_pct=100 * eps, razao_eps_sobre_piso=(eps / (math.exp(delta_min * L) - 1)) if delta_min > 0 else float("inf"),
                delta_log=d_log, eps_log_pct=100 * c_log, razao_log_sobre_eps=c_log / eps)


def analisa_aa(execs, eps, R, n_rep=5000, n_rep_A=300, seed=11, min_exec=4):
    res = dict(eps=eps, R=R, celulas={}, comparacao={})
    chaves = sorted({(e["classe"], e["modo"]) for e in execs})
    for cl, md in chaves:
        ex = [e for e in execs if e["classe"] == cl and e["modo"] == md]
        if len(ex) < min_exec:
            continue
        for op in OPS:
            res["celulas"][f"{cl}|{md}|{op}"] = celula(ex, op, eps, R, n_rep, n_rep_A, seed)
    ps = {k: v["p_shapiro"] for k, v in res["celulas"].items()}
    adj = A.holm(ps) if ps else {}
    for k, (pa, rej) in adj.items():
        res["celulas"][k]["p_shapiro_holm"] = pa
        res["celulas"][k]["normalidade_rejeitada"] = rej
    pa = {k: v["p_A_conjunto"] for k, v in res["celulas"].items()}
    for k, (p, rej) in (A.holm(pa) if pa else {}).items():
        res["celulas"][k]["p_A_holm"] = p
    res["normalidade_confirmada"] = bool(ps) and not any(rej for _p, rej in adj.values())
    res["metodo_recomendado"] = "t" if res["normalidade_confirmada"] else "bootstrap"
    for cl in sorted({c for c, _ in chaves}):
        for op in OPS:
            a = res["celulas"].get(f"{cl}|isolado|{op}"); b = res["celulas"].get(f"{cl}|ao_lado|{op}")
            if a and b:
                res["comparacao"][f"{cl}|{op}"] = welch(a["betas"], b["betas"])
    for k, c in res["celulas"].items():
        cl, md, op = k.split("|")
        if md == "e2_controle":
            b = c["betas"]; n = len(b)
            se = c["beta_sd"] / math.sqrt(n)
            t = c["beta_medio"] / se if se > 0 else float("nan")
            res["comparacao"][f"{cl}|{op}"] = dict(dif=c["beta_medio"], t=t, gl=n - 1, p=2 * (1 - A.t_cdf(abs(t), n - 1)),
                                                   tipo="beta do controle no E2 contra zero (t de uma amostra)")
    cel = list(res["celulas"].values())
    if cel:
        res["eps_piso_pct"] = max(c["eps_min_pct"] for c in cel)
        res["eps_log_pct"] = min(c["eps_log_pct"] for c in cel)
        res["eps_acima_do_piso"] = 100 * eps > res["eps_piso_pct"]
    return res


def escreve_md(res, caminho):
    L = [f"# A/A do controle (gerado por aa.py)\n", f"eps={res['eps']}, R={res['R']}\n",
         f"Normalidade confirmada (Shapiro-Wilk, Holm sobre {len(res['celulas'])} celulas): **{res['normalidade_confirmada']}**"
         f" -> metodo do teste B: **{res['metodo_recomendado']}**\n",
         "| classe | modo | op | n | beta medio | sd | W | p (SW) | p Holm | assim. | curt. | P(B passa) | p teste A (Holm) | eps min (%) | eps log (%) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, c in res["celulas"].items():
        cl, md, op = k.split("|")
        L.append(f"| {cl} | {md} | {op} | {c['n_exec']} | {c['beta_medio']:.4f} | {c['beta_sd']:.4f} | {c['W']:.3f} | {c['p_shapiro']:.3f} | "
                 f"{c['p_shapiro_holm']:.3f} | {c['assimetria']:.2f} | {c['curtose_excesso']:.2f} | {c['tamanho_B']:.3f} | "
                 f"{c.get('p_A_holm', float('nan')):.3f} | {c['eps_min_pct']:.1f} | {c['eps_log_pct']:.0f} |")
    if res["comparacao"]:
        L += ["", "## Contaminacao (ao_lado - isolado)", "| classe | op | dif. beta | t | gl | p |", "|---|---|---|---|---|---|"]
        for k, w in res["comparacao"].items():
            cl, op = k.split("|")
            L.append(f"| {cl} | {op} | {w['dif']:.4f} | {w['t']:.2f} | {w['gl']:.1f} | {w['p']:.3f} |")
    if "eps_piso_pct" in res:
        L += ["", f"Piso de epsilon (maior entre as celulas): {res['eps_piso_pct']:.1f}%; epsilon adotado: {100 * res['eps']:.0f}% "
              f"(acima do piso: {res['eps_acima_do_piso']}); epsilon de O(log N) na faixa: {res['eps_log_pct']:.0f}%."]
    open(caminho, "w", encoding="utf-8").write("\n".join(L) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dados", required=True); ap.add_argument("--eps", type=float, required=True)
    ap.add_argument("--R", type=int, default=16); ap.add_argument("--saida", default=None)
    ap.add_argument("--n_rep", type=int, default=5000); ap.add_argument("--n_rep_A", type=int, default=300)
    ap.add_argument("--classe"); ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--e2", default=None, help="pasta do E2: acrescenta o beta do CONTROLE ao lado da malha grande (contaminacao); so se o O(1) for confirmado")
    a = ap.parse_args(argv)
    ex = carrega_aa(a.dados, classe=a.classe)
    if a.e2:
        ex += controle_de_e2(a.e2, a.classe)
    res = analisa_aa(ex, a.eps, a.R, a.n_rep, a.n_rep_A, a.seed, min_exec=3 if a.e2 else 4)
    saida = a.saida or os.path.join(a.dados, "analise")
    os.makedirs(saida, exist_ok=True)
    json.dump(res, open(os.path.join(saida, "aa_resultados.json"), "w"), indent=1)
    escreve_md(res, os.path.join(saida, "AA_RESULTADOS.md"))
    print(open(os.path.join(saida, "AA_RESULTADOS.md"), encoding="utf-8").read())
    return res


if __name__ == "__main__":
    main()
