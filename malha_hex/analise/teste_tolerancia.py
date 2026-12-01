"""
teste_tolerancia.py -- teste estatistico de O(1). Python puro (sem numpy/scipy).

Dados: JSONs de e2_tempo_vs_tamanho (modo 'tempo'). Unidade de independencia = EXECUCAO. Split e simplify
analisados separadamente; Holm sobre os dois. Ver docs/.

Subcomandos
  testa      --dados PASTA --eps 0.20 [--ref_nivel 3] [--l3_mb 32] [--saida DIR] [--classe byte|...]
  dimensiona --dados PASTA_PILOTO --eps 0.20
  simula     [--reps 200] [--R 16] [--eps 0.2]
  compara-log --dados PASTA   (E1; ver e1_ciclo)

Funcoes principais (puras): carrega_e2, normaliza, beta_rho, teste_A, teste_B, holm, nivel_ref_seq,
ponto_mudanca, diagnosticos, dimensiona, simula.
"""
import argparse
import glob
import json
import math
import os
import random
import statistics
import sys

OPS = ("split", "simplify")
ALFA = 0.05


# =========================================================== matematica basica


def achar(pasta, padrao):
    """Arquivos que casam com `padrao` em `pasta` ou em suas subpastas diretas (resultados organizados em
    pastas, ou organizacao plana); ignora subpastas que comecam com "_" (configs de campanhas antigas)."""
    return sorted(set(glob.glob(os.path.join(pasta, padrao))
                      + [a for a in glob.glob(os.path.join(pasta, "*", padrao))
                         if not os.path.basename(os.path.dirname(a)).startswith("_")]))


def ols(X, y):
    """Minimos quadrados. X lista de linhas (com constante inclusa). Devolve coeficientes."""
    p = len(X[0])
    A = [[sum(X[i][a] * X[i][b] for i in range(len(X))) for b in range(p)] for a in range(p)]
    b = [sum(X[i][a] * y[i] for i in range(len(X))) for a in range(p)]
    for i in range(p):
        piv = max(range(i, p), key=lambda r: abs(A[r][i]))
        A[i], A[piv] = A[piv], A[i]; b[i], b[piv] = b[piv], b[i]
        if abs(A[i][i]) < 1e-300:
            return [float("nan")] * p
        for r in range(i + 1, p):
            f = A[r][i] / A[i][i]
            for c in range(i, p):
                A[r][c] -= f * A[i][c]
            b[r] -= f * b[i]
    x = [0.0] * p
    for i in range(p - 1, -1, -1):
        x[i] = (b[i] - sum(A[i][j] * x[j] for j in range(i + 1, p))) / A[i][i]
    return x


def inclinacao(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxx = sum((a - mx) ** 2 for a in x)
    if sxx == 0:
        return float("nan")
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx


def postos(v):
    idx = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[idx[j + 1]] == v[idx[i]]:
            j += 1
        for t in range(i, j + 1):
            r[idx[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a)); sb = math.sqrt(sum((x - mb) ** 2 for x in b))
    if sa == 0 or sb == 0:
        return 0.0
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def spearman(x, y):
    return pearson(postos(x), postos(y))


def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1 + aa / c; c = c if abs(c) > 1e-300 else 1e-300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1 + aa / c; c = c if abs(c) > 1e-300 else 1e-300
        de = d * c; h *= de
        if abs(de - 1) < 3e-14:
            break
    return h


def betainc(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lb) * _betacf(a, b, x) / a
    return 1 - math.exp(lb) * _betacf(b, a, 1 - x) / b


def t_cdf(t, df):
    x = df / (df + t * t)
    p = 0.5 * betainc(df / 2, 0.5, x)
    return 1 - p if t > 0 else p


def t_quantil(p, df):
    lo, hi = -50.0, 50.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def quantil(v, q):
    v = sorted(v)
    h = (len(v) - 1) * q
    i = int(math.floor(h)); j = min(i + 1, len(v) - 1)
    return v[i] + (v[j] - v[i]) * (h - i)


# =========================================================== carga
def carrega_e2(pasta, classe=None):
    """Le e2_*_tempo*.json. Devolve lista de execucoes:
    {classe, exec, tag, arquivo, estagios:[{estagio,nivel,N,bytes_F,carga,lotes,...}], parcial}.
    Arquivos da ordem aleatoria (um estagio cada) com o mesmo (classe,tag,exec) sao reunidos."""
    grupos = {}
    for arq in achar(pasta, "e2_*_tempo*.json"):
        with open(arq, encoding="utf-8") as f:
            d = json.load(f)["dados"]
        cfg = d["meta"]["config"]
        if classe and cfg["classe"] != classe:
            continue
        chave = (cfg["classe"], cfg.get("tag", ""), cfg["exec_id"], cfg["ordem"] == "aleatoria" and "alea" or "sub")
        g = grupos.setdefault(chave, dict(classe=cfg["classe"], tag=cfg.get("tag", ""), exec=cfg["exec_id"],
                                          ordem=chave[3], estagios=[], parcial=False, arquivos=[], cfg=cfg))
        g["estagios"].extend(d["estagios"]); g["parcial"] = g["parcial"] or d["meta"]["parcial"]
        g["arquivos"].append(arq)
    ex = list(grupos.values())
    for e in ex:
        e["estagios"].sort(key=lambda s: s["estagio"])
    return ex


def _media(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def serie(exe, op, norm=True):
    """Serie por estagio de uma execucao: lista de dict(estagio,N,y,carga,bytes_F,y_raw,y_ctl,lotes_y)."""
    campo = "ns_" + op
    out = []
    for s in exe["estagios"]:
        if not s.get("lotes"):
            continue
        a = [l["alvo"][campo] for l in s["lotes"]]
        c = [l["controle"][campo] for l in s["lotes"]]
        ma, mc = _media(a), _media(c)
        if ma is None or ma <= 0:
            continue
        y = ma / mc if (norm and mc and mc > 0) else ma
        ly = [l["alvo"][campo] / l["controle"][campo] if norm and l["controle"][campo] else l["alvo"][campo]
              for l in s["lotes"] if l["alvo"][campo] is not None]
        out.append(dict(estagio=s["estagio"], N=s["N"], y=y, carga=s["carga"], bytes_F=s["bytes_F"],
                        y_raw=ma, y_ctl=mc, lotes_y=ly, acerto=(s.get("acessos_puros") or {}).get("ns_acerto"),
                        fria=_media([l[campo] for l in s["cache_fria"]]) if s.get("cache_fria") else None))
    return out


def portoes(exe):
    """Sinalizacoes (nao exclui): ok dos lotes, assinatura/len, estabilidade do controle."""
    av = []
    for s in exe["estagios"]:
        for l in s.get("lotes", []):
            if not (l["alvo"]["ok"] and l["controle"]["ok"]):
                av.append(f"estagio {s['estagio']}: par inverso nao restaurou a malha")
        if s.get("assinatura_ok") is False or s.get("len_ok") is False:
            av.append(f"estagio {s['estagio']}: assinatura/len(F) mudou")
    for op in OPS:
        sr = serie(exe, op)
        c = [x["y_ctl"] for x in sr if x["y_ctl"]]
        if len(c) >= 3:
            cv = statistics.pstdev(c) / statistics.mean(c)
            if cv > 0.2:
                av.append(f"controle ({op}) instavel: CV={cv:.2f}")
    if exe["parcial"]:
        av.append("execucao parcial (limite de RAM/esgotada)")
    return av


# =========================================================== por execucao
def beta_rho(sr):
    x = [math.log(p["N"]) for p in sr]
    y = [math.log(p["y"]) for p in sr]
    return inclinacao(x, y), spearman([p["N"] for p in sr], [p["y"] for p in sr])


def estagios_comuns(execs, op):
    """Indices de estagio presentes em todas as execucoes (para a analise por nivel)."""
    c = None
    for e in execs:
        s = {p["estagio"] for p in serie(e, op)}
        c = s if c is None else c & s
    return sorted(c or [])


# =========================================================== Teste A
def teste_A(series, n_perm=100000, seed=1, n_boot=2000):
    """series: lista (uma por execucao) de listas de pontos. Estatistica = media dos rho de Spearman.
    Nula: nenhuma associacao N-tempo => permuta Y dentro da execucao. p bilateral; IC bootstrap por execucao."""
    rng = random.Random(seed)
    rhos = [spearman([p["N"] for p in s], [p["y"] for p in s]) for s in series]
    obs = sum(rhos) / len(rhos)
    rx = [postos([p["N"] for p in s]) for s in series]
    ry = [postos([p["y"] for p in s]) for s in series]
    ge = 0
    for _ in range(n_perm):
        tot = 0.0
        for a, b in zip(rx, ry):
            bb = b[:]; rng.shuffle(bb)
            tot += pearson(a, bb)
        if abs(tot / len(rx)) >= abs(obs) - 1e-12:
            ge += 1
    p = (ge + 1) / (n_perm + 1)
    boots = []
    for _ in range(n_boot):
        amostra = [rhos[rng.randrange(len(rhos))] for _ in rhos]
        boots.append(sum(amostra) / len(amostra))
    return dict(rho_medio=obs, p=p, ic95=[quantil(boots, .025), quantil(boots, .975)], rhos=rhos, n_perm=n_perm)


# =========================================================== Teste B
def delta_de(eps, Nmin, Nmax):
    return math.log(1 + eps) / math.log(Nmax / Nmin)


def teste_B(betas, delta, metodo="t", n_boot=10000, seed=2):
    """Nao-inferioridade unilateral: H0: beta >= delta ; H1: beta < delta. betas: um por execucao.
    metodo 't' (padrao; normalidade de beta_r verificada no A/A, ver aa_normalidade): limite superior de 95%
    = media + t(0,95; R-1) * s/sqrt(R); p = P(T_{R-1} <= (media-delta)/se).
    metodo 'bootstrap' (so se a normalidade for rejeitada): percentil 95 do bootstrap da media, reamostrando
    as execucoes; p = (#medias >= delta + 1)/(n_boot + 1). Um unico metodo decide; o outro nao e calculado."""
    R = len(betas)
    m = sum(betas) / R
    s = statistics.stdev(betas) if R > 1 else float("nan")
    se = s / math.sqrt(R) if R > 1 else float("nan")
    ul_t = m + t_quantil(1 - ALFA, R - 1) * se if R > 1 else float("nan")
    if metodo == "t":
        p = t_cdf((m - delta) / se, R - 1) if (R > 1 and se > 0) else (0.0 if m < delta else 1.0)
        return dict(metodo="t", beta_medio=m, sd=s, se=se, ul=ul_t, p=p, delta=delta, n=R, ul_t=ul_t)
    if metodo != "bootstrap":
        raise ValueError("metodo deve ser 't' ou 'bootstrap'")
    rng = random.Random(seed)
    bm = [sum(betas[rng.randrange(R)] for _ in range(R)) / R for _ in range(n_boot)]
    ul_b = quantil(bm, 1 - ALFA)
    p_b = (sum(1 for x in bm if x >= delta) + 1) / (n_boot + 1)
    return dict(metodo="bootstrap", beta_medio=m, sd=s, se=se, ul=ul_b, p=p_b, delta=delta, n=R, ul_t=ul_t)


def holm(ps, alfa=ALFA):
    """ps: dict nome->p. Devolve dict nome->(p_ajustado, rejeita)."""
    ordem = sorted(ps, key=lambda k: ps[k])
    m = len(ordem)
    out, maximo = {}, 0.0
    for i, k in enumerate(ordem):
        adj = min(1.0, (m - i) * ps[k])
        maximo = max(maximo, adj)
        out[k] = (maximo, maximo <= alfa)
    return out


# =========================================================== nivel ate onde O(1)
def razoes_ref(execs, op, ref_estagio):
    """Por estagio t: lista (uma por execucao) de Y_t/Y_ref."""
    res = {}
    for e in execs:
        sr = {p["estagio"]: p for p in serie(e, op)}
        if ref_estagio not in sr:
            continue
        for t, p in sr.items():
            res.setdefault(t, []).append(p["y"] / sr[ref_estagio]["y"])
    return res


def nivel_ref_seq(execs, op, eps, ref_estagio, n_boot=5000, seed=3):
    """Sequencia fixa: do menor ao maior estagio acima da referencia, H_t: razao >= 1+eps. Limite superior
    unilateral de 95% (bootstrap por execucao); aceita enquanto ul < 1+eps; PARA no primeiro nao aceito."""
    rz = razoes_ref(execs, op, ref_estagio)
    rng = random.Random(seed)
    linhas, L = [], ref_estagio
    parou = False
    for t in sorted(k for k in rz if k > ref_estagio):
        v = rz[t]
        bm = [sum(v[rng.randrange(len(v))] for _ in v) / len(v) for _ in range(n_boot)]
        ul = quantil(bm, 1 - ALFA)
        ok = ul < 1 + eps
        linhas.append(dict(estagio=t, razao_media=sum(v) / len(v), ul95=ul, aceito=ok and not parou))
        if not ok:
            parou = True
        elif not parou:
            L = t
    return dict(L_estrela=L, linhas=linhas, todos_aceitos=not parou)


def _dp_segmentos(y, w, K, minseg=2):
    """Particionamento otimo exato: custo[k][j] = menor soma ponderada de quadrados com k mudancas ate j."""
    n = len(y)
    P1 = [0.0] * (n + 1); P2 = [0.0] * (n + 1); PW = [0.0] * (n + 1)
    for i in range(n):
        P1[i + 1] = P1[i] + w[i] * y[i]; P2[i + 1] = P2[i] + w[i] * y[i] * y[i]; PW[i + 1] = PW[i] + w[i]

    def c(a, b):
        sw = PW[b] - PW[a]
        return (P2[b] - P2[a]) - (P1[b] - P1[a]) ** 2 / sw
    INF = float("inf")
    cost = [[INF] * (n + 1) for _ in range(K + 1)]
    ult = [[-1] * (n + 1) for _ in range(K + 1)]
    for j in range(minseg, n + 1):
        cost[0][j] = c(0, j)
    for k in range(1, K + 1):
        for j in range((k + 1) * minseg, n + 1):
            for a in range(k * minseg, j - minseg + 1):
                v = cost[k - 1][a] + c(a, j)
                if v < cost[k][j]:
                    cost[k][j] = v; ult[k][j] = a
    res = []
    for k in range(K + 1):
        if cost[k][n] < INF:
            cuts, j = [], n
            for kk in range(k, 0, -1):
                a = ult[kk][j]; cuts.append(a); j = a
            res.append((k, cost[k][n], sorted(cuts)))
    return res


def ponto_mudanca(execs, op, K=2, n_boot=500, seed=4, minseg=2):
    """Modelo de media constante por trechos sobre ln(Y) medio por estagio, pesos 1/se^2 (entre execucoes).
    Penalidade 2 ln n por mudanca. IC da localizacao por bootstrap por execucao."""
    est = estagios_comuns(execs, op)
    if len(est) < 2 * minseg:
        return dict(n_mudancas=0, aviso="estagios insuficientes")
    tab = []
    for e in execs:
        sr = {p["estagio"]: math.log(p["y"]) for p in serie(e, op)}
        tab.append([sr[t] for t in est])
    Nmed = []
    for t in est:
        Nmed.append(statistics.mean([p["N"] for e in execs for p in serie(e, op) if p["estagio"] == t]))

    def ajusta(tb):
        R = len(tb)
        m = [sum(tb[r][j] for r in range(R)) / R for j in range(len(est))]
        v = [(statistics.variance([tb[r][j] for r in range(R)]) / R if R > 1 else 1e-6) for j in range(len(est))]
        piso = max(1e-12, 1e-6 * max(v))
        w = [1 / max(x, piso) for x in v]
        n = len(m)
        cand = _dp_segmentos(m, w, K, minseg)
        pen = 2 * math.log(n)
        melhor = min(cand, key=lambda t: t[1] + pen * t[0])
        return m, w, melhor
    m, w, (k, _c, cuts) = ajusta(tab)
    out = dict(n_mudancas=k, estagios=est, N_medio=Nmed, ln_y_medio=m)
    if k:
        seg = [0] + cuts + [len(est)]
        medias = []
        for a, b in zip(seg, seg[1:]):
            sw = sum(w[a:b]); medias.append(sum(w[i] * m[i] for i in range(a, b)) / sw)
        out["posicoes"] = [est[c] for c in cuts]            # primeiro estagio do novo trecho
        out["N_na_mudanca"] = [Nmed[c] for c in cuts]
        out["saltos_pct"] = [100 * (math.exp(medias[i + 1] - medias[i]) - 1) for i in range(k)]
        rng = random.Random(seed)
        locs = [[] for _ in range(k)]
        for _ in range(n_boot):
            tb = [tab[rng.randrange(len(tab))] for _ in tab]
            try:
                _m, _w, (kb, _cb, cb) = ajusta(tb)
            except ZeroDivisionError:
                continue
            if kb == k:
                for i in range(k):
                    locs[i].append(est[cb[i]])
        out["ic95_posicao"] = [[quantil(l, .025), quantil(l, .975)] if l else None for l in locs]
        out["boot_mesmo_k"] = [len(l) / max(n_boot, 1) for l in locs]
    return out


# =========================================================== diagnosticos
def diagnosticos(execs, op, L3_bytes):
    d = {}
    quad, carga_c, razao_acerto, razao_fria = [], [], [], []
    for e in execs:
        sr = serie(e, op)
        if len(sr) < 4:
            continue
        lx = [math.log(p["N"]) for p in sr]; ly = [math.log(p["y"]) for p in sr]
        xm = sum(lx) / len(lx)
        c = ols([[1, x - xm, (x - xm) ** 2] for x in lx], ly)
        quad.append(c[2])
        c2 = ols([[1, x, p["carga"]] for x, p in zip(lx, sr)], ly)
        carga_c.append(c2[2])
        if op == "split" or True:
            ra = [(math.log(p["N"]), math.log(p["y_raw"] / p["acerto"])) for p in sr if p["acerto"] and p["acerto"] > 0]
            if len(ra) >= 3:
                razao_acerto.append(inclinacao([a for a, _ in ra], [b for _, b in ra]))
        if op == "simplify":
            fr = [p["fria"] / p["y_raw"] for p in sr if p["fria"]]
            if fr:
                razao_fria.append(sum(fr) / len(fr))

    def resumo(v):
        return dict(media=_media(v), n=len(v), sd=statistics.stdev(v) if len(v) > 1 else None) if v else None
    d["coef_quadratico_lnN"] = resumo(quad)
    d["coef_carga_dict"] = resumo(carga_c)
    d["beta_razao_a_acessos_puros"] = resumo(razao_acerto)
    d["razao_cache_fria_sobre_normal"] = resumo(razao_fria)
    # faixa B: estagios com bytes_F > 2*L3
    bet = []
    for e in execs:
        sr = [p for p in serie(e, op) if p["bytes_F"] > 2 * L3_bytes]
        if len(sr) >= 3:
            bet.append(inclinacao([math.log(p["N"]) for p in sr], [math.log(p["y"]) for p in sr]))
    d["beta_faixa_B"] = resumo(bet)
    return d


def razao_simplify_split(execs):
    """beta da razao simplify/split contra ln N (comparacao entre operacoes)."""
    bs = []
    for e in execs:
        a = {p["estagio"]: p for p in serie(e, "split")}; b = {p["estagio"]: p for p in serie(e, "simplify")}
        t = sorted(set(a) & set(b))
        if len(t) >= 3:
            bs.append(inclinacao([math.log(a[i]["N"]) for i in t], [math.log(b[i]["y"] / a[i]["y"]) for i in t]))
    return dict(media=_media(bs), n=len(bs))


# =========================================================== analise completa
def analisa(execs, eps, ref_nivel=3, l3_mb=32, n_perm=100000, n_boot=10000, n_boot_nivel=5000, metodo="t"):
    """Analise de UMA classe. execs: lista de execucoes (>=2)."""
    res = dict(eps=eps, n_exec=len(execs), ops={}, avisos={})
    for e in execs:
        a = portoes(e)
        if a:
            res["avisos"][f"x{e['exec']}"] = a
    ps = {}
    for op in OPS:
        series = [serie(e, op) for e in execs]
        series = [s for s in series if len(s) >= 3]
        if len(series) < 2:
            res["ops"][op] = dict(erro="execucoes insuficientes")
            continue
        Nmin = statistics.mean([s[0]["N"] for s in series]); Nmax = statistics.mean([s[-1]["N"] for s in series])
        delta = delta_de(eps, Nmin, Nmax)
        br = [beta_rho(s) for s in series]
        A = teste_A(series, n_perm=n_perm, n_boot=min(n_boot, 2000))
        B = teste_B([b for b, _ in br], delta, metodo=metodo, n_boot=n_boot)
        # estagio de referencia: o primeiro com nivel >= ref_nivel nas execucoes
        nivel_de = {s["estagio"]: s["nivel"] for e in execs for s in e["estagios"]}
        cand = [t for t in sorted(nivel_de) if nivel_de[t] >= ref_nivel]
        ref = cand[0] if cand else sorted(nivel_de)[0]
        res["ops"][op] = dict(Nmin=Nmin, Nmax=Nmax, delta=delta, betas=[b for b, _ in br], A=A, B=B,
                              crescimento_max_plausivel_pct=100 * ((Nmax / Nmin) ** B["ul"] - 1),
                              ref_estagio=ref,
                              nivel=nivel_ref_seq(execs, op, eps, ref, n_boot=n_boot_nivel),
                              mudanca=ponto_mudanca(execs, op),
                              diag=diagnosticos(execs, op, l3_mb * 1024 * 1024))
        ps[op] = B["p"]
    adj = holm(ps) if ps else {}
    for op, (pa, rej) in adj.items():
        res["ops"][op]["B"]["p_holm"] = pa
        res["ops"][op]["B"]["nao_inferior"] = rej
        res["ops"][op]["veredito"] = ("O(1) dentro da tolerancia" if rej else "NAO se pode afirmar O(1) na tolerancia")
    res["razao_simplify_split_beta"] = razao_simplify_split(execs)
    return res


def escreve_md(res_por_classe, caminho):
    L = ["# RESULTADOS DO TESTE DE TOLERANCIA (gerado por teste_tolerancia.py)\n"]
    for cl, r in res_por_classe.items():
        L.append(f"## Classe {cl} (execucoes: {r['n_exec']}, eps={r['eps']})\n")
        for op, o in r["ops"].items():
            if "erro" in o:
                L.append(f"- {op}: {o['erro']}"); continue
            B, A = o["B"], o["A"]
            L.append(f"### {op}\n- N: {o['Nmin']:.0f} -> {o['Nmax']:.0f}; delta={o['delta']:.4f}")
            L.append(f"- beta medio={B['beta_medio']:.4f}, limite superior 95%={B['ul']:.4f} "
                     f"(crescimento maximo plausivel {o['crescimento_max_plausivel_pct']:.1f}%), p_Holm={B.get('p_holm', float('nan')):.4f}")
            L.append(f"- Teste A: rho medio={A['rho_medio']:.3f}, p={A['p']:.4f}, IC95={A['ic95'][0]:.3f}..{A['ic95'][1]:.3f}")
            L.append(f"- Veredito: {o.get('veredito')}")
            nv = o["nivel"]
            L.append(f"- Ate que estagio e O(1) (sequencia fixa): L*={nv['L_estrela']} (todos aceitos: {nv['todos_aceitos']})")
            m = o["mudanca"]
            if m.get("n_mudancas"):
                L.append(f"- Ponto de mudanca: estagios {m['posicoes']} (N~{[round(x) for x in m['N_na_mudanca']]}), saltos {[round(x,1) for x in m['saltos_pct']]}%")
            else:
                L.append("- Ponto de mudanca: nenhum detectado")
        if r["avisos"]:
            L.append("\nAvisos: " + json.dumps(r["avisos"], ensure_ascii=False))
        L.append("")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(L))


# =========================================================== dimensiona
def dimensiona(execs, eps, custo_relogio_ns=None):
    out = {}
    for op in OPS:
        series = [serie(e, op) for e in execs]
        series = [s for s in series if len(s) >= 3]
        if len(series) < 2:
            out[op] = dict(erro="precisa de >= 2 execucoes"); continue
        Nmin = statistics.mean([s[0]["N"] for s in series]); Nmax = statistics.mean([s[-1]["N"] for s in series])
        delta = delta_de(eps, Nmin, Nmax)
        betas = [beta_rho(s)[0] for s in series]
        sd = statistics.stdev(betas)
        R0 = len(betas)
        t = t_quantil(1 - ALFA, max(R0 - 1, 1))
        R_nec = math.ceil((2 * t * sd / delta) ** 2)
        within = statistics.mean([statistics.pstdev(p["lotes_y"]) / statistics.mean(p["lotes_y"])
                                  for s in series for p in s if len(p["lotes_y"]) > 1])
        ns_op = statistics.median([p["y_raw"] for s in series for p in s])
        d = dict(delta=delta, sd_beta_entre_execucoes=sd, R_piloto=R0, R_necessario=R_nec,
                 cv_dentro_do_estagio=within, ns_por_op_mediano=ns_op)
        if custo_relogio_ns:
            d["k_minimo_relogio_1pct"] = math.ceil(100 * custo_relogio_ns / ns_op)
        out[op] = d
    ts = [e["estagios"][-1] for e in execs if e["estagios"]]
    out["tempo_total_por_execucao_s"] = _media([sum(s.get("t_construcao_s", 0) + s.get("t_medida_s", 0) for s in e["estagios"]) for e in execs])
    out["rss_max_bytes"] = max([s.get("rss") or 0 for e in execs for s in e["estagios"]] or [0])
    return out


# =========================================================== simula
def gera_sintetico(R, n_est, beta, degrau_pct, estagio_degrau, sd_exec=0.03, sd_lote=0.02, m=5,
                   Nmin=355, razao_N=6.0, rng=None):
    rng = rng or random.Random(0)
    execs = []
    for r in range(R):
        nivel_r = rng.gauss(0, sd_exec)
        est = []
        for t in range(n_est):
            N = Nmin * razao_N ** t
            ln = math.log(1.5) + nivel_r + beta * math.log(N / Nmin) + (math.log(1 + degrau_pct / 100) if (estagio_degrau is not None and t >= estagio_degrau) else 0)
            lotes = [dict(alvo=dict(ns_split=math.exp(ln + rng.gauss(0, sd_lote)) * 1000, ns_simplify=math.exp(ln + rng.gauss(0, sd_lote)) * 1000, ok=True),
                          controle=dict(ns_split=1000.0, ns_simplify=1000.0, ok=True)) for _ in range(m)]
            est.append(dict(estagio=t, nivel=t + 1, N=N, bytes_F=N * 100, carga=0.4, lotes=lotes, assinatura_ok=True, len_ok=True))
        execs.append(dict(classe="sim", exec=r, tag="", ordem="sub", estagios=est, parcial=False))
    return execs


def simula(reps=200, R=16, n_est=10, eps=0.20, n_perm=1000, n_boot=500, seed=7):
    rng = random.Random(seed)
    Nmin, razao = 355, 6.0
    Nmax = Nmin * razao ** (n_est - 1)
    delta = delta_de(eps, Nmin, Nmax)
    cenarios = [("beta=0", 0.0, 0, None), ("beta=delta/2", delta / 2, 0, None), ("beta=delta", delta, 0, None),
                ("beta=2delta", 2 * delta, 0, None), ("degrau 30% no estagio 6", 0.0, 30, 6)]
    out = {}
    for nome, beta, deg, est in cenarios:
        pB = pA = acertoL = acertoC = 0
        for _ in range(reps):
            ex = gera_sintetico(R, n_est, beta, deg, est, Nmin=Nmin, razao_N=razao, rng=rng)
            series = [serie(e, "split") for e in ex]
            betas = [beta_rho(s)[0] for s in series]
            B = teste_B(betas, delta, metodo="t", n_boot=n_boot, seed=rng.randrange(10 ** 6))
            pB += B["ul"] < delta
            A = teste_A(series, n_perm=n_perm, n_boot=10, seed=rng.randrange(10 ** 6))
            pA += A["p"] < ALFA
            if est is not None:
                nv = nivel_ref_seq(ex, "split", eps, 2, n_boot=300, seed=rng.randrange(10 ** 6))
                acertoL += nv["L_estrela"] == est - 1
                pm = ponto_mudanca(ex, "split", n_boot=0)
                acertoC += pm.get("posicoes") == [est]
        out[nome] = dict(P_B_passa=pB / reps, P_A_significativo=pA / reps,
                         L_estrela_correto=(acertoL / reps if est is not None else None),
                         mudanca_correta=(acertoC / reps if est is not None else None))
    return dict(reps=reps, R=R, n_est=n_est, eps=eps, delta=delta, cenarios=out)


# =========================================================== E3
def carrega_e3(pasta, classe=None):
    ex = []
    for arq in achar(pasta, "e3_*.json"):
        d = json.load(open(arq, encoding="utf-8"))["dados"]
        cfg = d["meta"]["config"]
        if classe and cfg["classe"] != classe:
            continue
        ex.append(dict(classe=cfg["classe"], exec=cfg["exec_id"], estagios=d["estagios"], parcial=d["meta"]["parcial"]))
    return ex


def _ic_boot(v, n_boot=5000, seed=5):
    rng = random.Random(seed)
    bm = sorted(sum(v[rng.randrange(len(v))] for _ in v) / len(v) for _ in range(n_boot))
    return [quantil(bm, .025), quantil(bm, .975)]


def analisa_e3(execs, n_boot=5000):
    """Por estagio: razao simplify/split (pareada por execucao), razao fria/normal do simplify, razao
    ablacao/normal do simplify, com IC95 bootstrap por execucao; e operacoes de dict por chamada."""
    est = sorted({s["estagio"] for e in execs for s in e["estagios"]})
    out = []
    for t in est:
        r_ss, r_fria, r_abl, N = [], [], [], []
        ops_sp, ops_sm = [], []
        for e in execs:
            for s in e["estagios"]:
                if s["estagio"] != t or not s["lotes"]:
                    continue
                L = s["lotes"]
                n_sp = _media([l["normal"]["ns_split"] for l in L]); n_sm = _media([l["normal"]["ns_simplify"] for l in L])
                a_sm = _media([l["abl"]["ns_simplify"] for l in L])
                fr = [l["fria"]["ns_simplify"] for l in L if l["fria"]]
                if n_sp and n_sm:
                    r_ss.append(n_sm / n_sp)
                    if a_sm:
                        r_abl.append(a_sm / n_sm)
                    if fr:
                        r_fria.append(_media(fr) / n_sm)
                N.append(s["N"])
                ops_sp.append(s["estrutural"]["split"]["max"]); ops_sm.append(s["estrutural"]["simplify"]["max"])
        if not r_ss:
            continue
        def com_ic(v):
            return dict(media=sum(v) / len(v), ic95=_ic_boot(v, n_boot) if len(v) > 1 else None, n=len(v)) if v else None
        out.append(dict(estagio=t, N=_media(N), simplify_sobre_split=com_ic(r_ss), fria_sobre_normal=com_ic(r_fria),
                        ablacao_sobre_normal=com_ic(r_abl), ops_dict_max_split=max(ops_sp), ops_dict_max_simplify=max(ops_sm)))
    return out


# =========================================================== E1: efeito do log
def carrega_e1(pasta, classe=None, dobrado=False):
    ex = []
    pad = "e1_*_tempo_logdobrado.json" if dobrado else "e1_*_tempo.json"
    for arq in achar(pasta, pad):
        d = json.load(open(arq, encoding="utf-8"))["dados"]
        cfg = d["meta"]["config"]
        if classe and cfg["classe"] != classe:
            continue
        ex.append(dict(classe=cfg["classe"], exec=cfg["exec_id"], d=d))
    return ex


def _desc_por_estagio(e):
    """ns/op medio da descida e dos splits da subida, por estagio."""
    desc = {x["estagio"]: (sum(ns for _n, ns in x["lotes_ns"]) / max(sum(n for n, _ns in x["lotes_ns"]), 1))
            for x in e["d"]["descida"] if x["lotes_ns"]}
    sub = {s["estagio"]: (sum(ns for _n, ns in s["lotes_ns"]) / max(sum(n for n, _ns in s["lotes_ns"]), 1))
           for s in e["d"]["subida"] if s.get("lotes_ns")}
    return desc, sub


def razao_grupos(a, b, n_boot=5000, seed=6, nivel=0.90):
    """Razao das medias a/b (grupos de execucoes independentes). IC (padrao 90%, como o TOST) por bootstrap
    que reamostra as execucoes de cada grupo."""
    rng = random.Random(seed)
    r = []
    for _ in range(n_boot):
        ma = sum(a[rng.randrange(len(a))] for _ in a) / len(a)
        mb = sum(b[rng.randrange(len(b))] for _ in b) / len(b)
        r.append(ma / mb)
    q = (1 - nivel) / 2
    return dict(razao=(sum(a) / len(a)) / (sum(b) / len(b)), ic=[quantil(r, q), quantil(r, 1 - q)])


def compara_log(pasta, eps_log=0.20, classe=None, n_boot=5000):
    """Efeito do log sobre o tempo: por estagio, razao (simplify da descida E1 com log) / (simplify do E2, sem log)
    e razao (E1 log dobrado)/(E1 log normal). Equivalencia: IC90% dentro de [1/(1+e), 1+e]."""
    e1 = carrega_e1(pasta, classe); e1d = carrega_e1(pasta, classe, True); e2 = carrega_e2(pasta, classe)
    out = {}
    for cl in sorted({e["classe"] for e in e1}):
        A = [_desc_por_estagio(e)[0] for e in e1 if e["classe"] == cl]
        D = [_desc_por_estagio(e)[0] for e in e1d if e["classe"] == cl]
        S = [{p["estagio"]: p["y_raw"] for p in serie(e, "simplify", norm=False)} for e in e2 if e["classe"] == cl]
        linhas = []
        est = sorted(set.intersection(*[set(x) for x in A])) if A else []
        for t in est:
            li = dict(estagio=t)
            for nome, outro in (("log_sobre_E2", S), ("dobrado_sobre_log", None)):
                if nome == "log_sobre_E2":
                    num, den = [x[t] for x in A], [x[t] for x in S if t in x]
                else:
                    num, den = [x[t] for x in D if t in x], [x[t] for x in A]
                if len(num) >= 2 and len(den) >= 2:
                    r = razao_grupos(num, den, n_boot)
                    r["equivalente"] = (r["ic"][0] > 1 / (1 + eps_log)) and (r["ic"][1] < 1 + eps_log)
                    li[nome] = r
            linhas.append(li)
        out[cl] = dict(eps_log=eps_log, estagios=linhas)
    return out


# =========================================================== CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for nome in ("testa", "dimensiona"):
        p = sub.add_parser(nome)
        p.add_argument("--dados", required=True); p.add_argument("--eps", type=float, required=True)
        p.add_argument("--classe"); p.add_argument("--ref_nivel", type=int, default=3)
        p.add_argument("--l3_mb", type=float, default=32.0); p.add_argument("--saida", default=None)
        p.add_argument("--n_perm", type=int, default=100000); p.add_argument("--n_boot", type=int, default=10000)
        p.add_argument("--metodo", choices=["t", "bootstrap"], default="t", help="metodo unico do teste B (t se o A/A confirma a normalidade)")
    p = sub.add_parser("e3")
    p.add_argument("--dados", required=True); p.add_argument("--classe"); p.add_argument("--saida", default=None)
    p = sub.add_parser("compara-log")
    p.add_argument("--dados", required=True); p.add_argument("--classe"); p.add_argument("--eps_log", type=float, default=0.20)
    p.add_argument("--saida", default=None)
    p = sub.add_parser("simula")
    p.add_argument("--reps", type=int, default=200); p.add_argument("--R", type=int, default=16)
    p.add_argument("--eps", type=float, default=0.20); p.add_argument("--saida", default=None)
    a = ap.parse_args(argv)
    if a.cmd == "simula":
        r = simula(a.reps, a.R, eps=a.eps)
        print(json.dumps(r, indent=1))
        if a.saida:
            os.makedirs(a.saida, exist_ok=True)
            json.dump(r, open(os.path.join(a.saida, "simulacao.json"), "w"), indent=1)
        return r
    if a.cmd == "compara-log":
        r = compara_log(a.dados, a.eps_log, a.classe)
        saida = a.saida or os.path.join(a.dados, "analise")
        os.makedirs(saida, exist_ok=True)
        json.dump(r, open(os.path.join(saida, "compara_log.json"), "w"), indent=1)
        print("gravado em", saida)
        return r
    if a.cmd == "e3":
        ex = carrega_e3(a.dados, a.classe)
        por3 = {}
        for e in ex:
            por3.setdefault(e["classe"], []).append(e)
        r = {cl: analisa_e3(v) for cl, v in por3.items()}
        saida = a.saida or os.path.join(a.dados, "analise")
        os.makedirs(saida, exist_ok=True)
        json.dump(r, open(os.path.join(saida, "analise_e3.json"), "w"), indent=1)
        print("gravado em", saida)
        return r
    execs = carrega_e2(a.dados, a.classe)
    por = {}
    for e in execs:
        por.setdefault(e["classe"], []).append(e)
    if a.cmd == "dimensiona":
        r = {cl: dimensiona(v, a.eps) for cl, v in por.items()}
        print(json.dumps(r, indent=1, default=str)); return r
    r = {cl: analisa(v, a.eps, a.ref_nivel, a.l3_mb, a.n_perm, a.n_boot, metodo=a.metodo) for cl, v in por.items()}
    saida = a.saida or os.path.join(a.dados, "analise")
    os.makedirs(saida, exist_ok=True)
    json.dump(r, open(os.path.join(saida, "teste_tolerancia.json"), "w"), indent=1, default=str)
    escreve_md(r, os.path.join(saida, "RESULTADOS.md"))
    print("gravado em", saida)
    return r


if __name__ == "__main__":
    main()
