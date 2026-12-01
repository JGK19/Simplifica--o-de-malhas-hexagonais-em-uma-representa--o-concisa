"""
instaveis.py -- o que muda na analise de constancia e no piso do A/A se as execucoes com controle INSTAVEL forem retiradas.

"Instavel" = sinalizacao de teste_tolerancia.portoes: dentro de UMA execucao, o coeficiente de variacao (desvio-padrao populacional / media) do tempo
do CONTROLE (a malha de nivel 4, de tamanho fixo) ao longo dos 10 estagios passa de 20 % em alguma das operacoes. E uma propriedade da execucao
(o aparelho de medida derivou), nao da inclinacao beta nem do A/A; mas as execucoes do A/A tambem sao sinalizadas do mesmo modo.

Saidas (Markdown):
  11.1 quantas execucoes de E2 e de A/A sao sinalizadas, por classe, e por hora de inicio (se _log.txt existe na pasta)
  11.2 piso de epsilon do A/A (mesmo calculo de aa.py: reamostragem com reposicao de R execucoes, quantil 0,90 do limite superior t)
       com todas as execucoes e so com as estaveis, para R = 8 (o numero de execucoes do E2) e R = 16
  11.3 teste de constancia do E2 (mesmo critério: eps, limite superior t de 95 %), com todas e so com as estaveis, e um CONTROLE: a mesma quantidade
       de execucoes retiradas ao acaso (efeito de ter menos execucoes, sem o criterio de estabilidade)
  11.4 o teste completo (teste_tolerancia.py testa: testes A e B com Holm) sobre as execucoes estaveis

Uso:  python -m malha_hex.analise.instaveis --dados resultados/<campanha> [--eps 0.20] [--R 8] [--md SAIDA.md]
"""
import argparse
import collections
import glob
import json
import math
import os
import random
import shutil
import statistics
import subprocess
import sys
import tempfile

from malha_hex.analise import teste_tolerancia as A

CL = ("dotted", "slots", "byte", "intkey", "floatkey", "numba", "sorted")
NM = dict(dotted="Dotted", slots="Slots", byte="Byte", intkey="IntKey", floatkey="FloatKey", numba="Numba", sorted="Sorted")


def _f(x, n=3):
    return "—" if x is None else f"{x:.{n}f}".replace(".", ",")


def _tab(cab, linhas):
    s = "| " + " | ".join(cab) + " |\n|" + "|".join(["---"] * len(cab)) + "|\n"
    for l in linhas:
        s += "| " + " | ".join(str(c) for c in l) + " |\n"
    return s


def carrega(dados, tipo):
    """{classe: [(arquivo, execucao, instavel?)]}; tipo 'e2' ou 'aa' (mesmos leitores de teste_tolerancia e aa)."""
    from malha_hex.analise import aa as AAm
    out = {c: [] for c in CL}
    ex = A.carrega_e2(dados) if tipo == "e2" else AAm.carrega_aa(dados, modo="isolado")
    for e in ex:
        if tipo == "e2" and e["ordem"] != "sub":
            continue
        c = e["classe"]
        if c not in out:
            continue
        arq = e["arquivos"][0] if tipo == "e2" else e["arquivo"]
        inst = any("instavel" in a for a in A.portoes(e))
        out[c].append((arq, e, inst))
    return out


def horarios(dados):
    h = {}
    p = os.path.join(dados, "_log.txt")
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            q = l.split("\t")
            if len(q) >= 3:
                h[q[1]] = q[0]
    return h


def betas_de(execs, op):
    out = []
    for e in execs:
        s = A.serie(e, op)
        if len(s) >= 3:
            out.append(A.beta_rho(s)[0])
    return out


def limites(execs, op):
    sr = [A.serie(e, op) for e in execs]
    sr = [s for s in sr if len(s) >= 3]
    Nmin = statistics.mean([s[0]["N"] for s in sr])
    Nmax = statistics.mean([s[-1]["N"] for s in sr])
    return Nmin, Nmax


def piso(betas, L, R, n_rep, seed):
    """mesmo calculo de aa.celula."""
    rng = random.Random(seed)
    n = len(betas)
    tq = A.t_quantil(1 - A.ALFA, R - 1)
    uls = []
    for _ in range(n_rep):
        b = [betas[rng.randrange(n)] for _ in range(R)]
        m = sum(b) / R
        se = statistics.stdev(b) / math.sqrt(R)
        uls.append(m + tq * se)
    dmin = A.quantil(uls, 0.90)
    return 100 * (math.exp(dmin * L) - 1)


def ul_t(betas):
    n = len(betas)
    if n < 2:
        return None
    return sum(betas) / n + A.t_quantil(1 - A.ALFA, n - 1) * statistics.stdev(betas) / math.sqrt(n)


def gera(dados, eps=0.20, R=8, n_rep=3000, n_ctrl=2000, metodo="t"):
    E2 = carrega(dados, "e2")
    AA = carrega(dados, "aa")
    H = horarios(dados)
    L = ["## 11. Execuções com controle instável (análise descritiva; não vai para o artigo)\n",
         "Gerado por `instaveis.py`. Instável = o coeficiente de variação do tempo do controle ao longo dos 10 estágios de UMA execução passa de 20 % "
         "em alguma operação (sinalização de `teste_tolerancia.portoes`). É uma propriedade da execução, diferente da inclinação β e do A/A; "
         "as execuções do A/A são sinalizadas pelo mesmo critério.\n"]

    # ------------------------------------------------------------------ 11.1
    L.append("### 11.1 Quantas execuções são sinalizadas\n")
    lin = []
    for c in CL:
        a, b = E2[c], AA[c]
        lin.append([NM[c], f"{sum(x[2] for x in a)}/{len(a)}", f"{sum(x[2] for x in b)}/{len(b)}"])
    ta, tb = sum(x[2] for c in CL for x in E2[c]), sum(len(E2[c]) for c in CL)
    la, lb = sum(x[2] for c in CL for x in AA[c]), sum(len(AA[c]) for c in CL)
    lin.append(["**total**", f"**{ta}/{tb}**", f"**{la}/{lb}**"])
    L.append(_tab(["classe", "E2 (execuções sinalizadas)", "A/A (execuções sinalizadas)"], lin))
    if H:
        L.append("\nPor hora de término (relógio da máquina que rodou a campanha), execuções sinalizadas / execuções:\n")
        cnt = {"E2": collections.defaultdict(lambda: [0, 0]), "A/A": collections.defaultdict(lambda: [0, 0])}
        for nome, D in (("E2", E2), ("A/A", AA)):
            for c in CL:
                for g, e, inst in D[c]:
                    t = H.get(os.path.basename(g))
                    if t:
                        k = t[:13] + "h"
                        cnt[nome][k][0] += 1
                        cnt[nome][k][1] += inst
        horas = sorted(set(cnt["E2"]) | set(cnt["A/A"]))
        L.append(_tab(["hora"] + ["E2", "A/A"], [[h] + [f"{cnt[n][h][1]}/{cnt[n][h][0]}" if h in cnt[n] else "—" for n in ("E2", "A/A")] for h in horas]))

    # ------------------------------------------------------------------ 11.2
    L.append("\n### 11.2 Piso de ε do A/A, com todas as execuções e só com as estáveis\n")
    L.append("Mesmo cálculo de `aa.py`: R execuções sorteadas com reposição das execuções do A/A, limite superior t unilateral de 95 % de β, "
             "quantil 0,90 desse limite, convertido em crescimento entre o menor e o maior N. R = 8 é o número de execuções do E2; R = 16 é o argumento "
             "usado por a analise da campanha. σβ = desvio-padrão de β entre as execuções.\n")
    lin = []
    pisos = {k: [] for k in ("t8", "e8", "t16", "e16")}
    for c in CL:
        for op in A.OPS:
            todas = [e for g, e, i in AA[c]]
            est = [e for g, e, i in AA[c] if not i]
            if len(est) < 4:
                continue
            Nmin, Nmax = limites(todas, op)
            Lg = math.log(Nmax / Nmin)
            bt, be = betas_de(todas, op), betas_de(est, op)
            r = [piso(bt, Lg, 8, n_rep, 1), piso(be, Lg, 8, n_rep, 1), piso(bt, Lg, 16, n_rep, 1), piso(be, Lg, 16, n_rep, 1)]
            for k, v in zip(pisos, r):
                pisos[k].append(v)
            lin.append([NM[c], op, len(bt), len(be), _f(statistics.stdev(bt), 4), _f(statistics.stdev(be), 4)] + [f"{v:.1f} %" for v in r])
    L.append(_tab(["classe", "operação", "n todas", "n estáveis", "σβ todas", "σβ estáveis", "piso R=8 todas", "piso R=8 estáveis", "piso R=16 todas", "piso R=16 estáveis"], lin))
    if pisos["t8"]:
        L.append(f"\nMaior piso entre as células: R=8: {max(pisos['t8']):.1f} % (todas), {max(pisos['e8']):.1f} % (estáveis); "
                 f"R=16: {max(pisos['t16']):.1f} % (todas), {max(pisos['e16']):.1f} % (estáveis). ε adotado: {100 * eps:.0f} %.\n")

    # ------------------------------------------------------------------ 11.3
    L.append("\n### 11.3 Teste de constância do E2 sem as execuções instáveis\n")
    L.append(f"Limite superior t de 95 % de β contra δ = ln(1+ε)/ln(Nmax/Nmin), ε = {100 * eps:.0f} %; crescimento = (Nmax/Nmin)^limite − 1. "
             "'Controle aleatório' retira ao acaso o mesmo número de execuções que as instáveis (2.000 sorteios) e mostra a fração dos sorteios em que o "
             "limite fica abaixo de δ: é o efeito de ter menos execuções, sem o critério de estabilidade. Sem correção de Holm nem teste A (ver 11.4).\n")
    rng = random.Random(7)
    lin = []
    for c in CL:
        for op in A.OPS:
            todas = [e for g, e, i in E2[c]]
            est = [e for g, e, i in E2[c] if not i]
            if len(est) < 3:
                lin.append([NM[c], op, len(todas), len(est), "—", "—", "—", "—", "—", "—"])
                continue
            Nmin, Nmax = limites(todas, op)
            Lg = math.log(Nmax / Nmin)
            delta = math.log(1 + eps) / Lg
            bt, be = betas_de(todas, op), betas_de(est, op)
            ut, ue = ul_t(bt), ul_t(be)
            ok = 0
            for _ in range(n_ctrl):
                sub = rng.sample(bt, len(be))
                ok += ul_t(sub) < delta
            lin.append([NM[c], op, len(bt), len(be), _f(sum(bt) / len(bt)), _f(sum(be) / len(be)), f"{100 * (math.exp(ut * Lg) - 1):.0f} %",
                        f"{100 * (math.exp(ue * Lg) - 1):.0f} %", "sim" if ue < delta else "não", f"{100 * ok / n_ctrl:.0f} %"])
    L.append(_tab(["classe", "operação", "n todas", "n estáveis", "β todas", "β estáveis", "crescimento (limite) todas", "crescimento (limite) estáveis",
                   "estáveis: limite < δ?", "controle aleatório: fração < δ"], lin))

    # ------------------------------------------------------------------ 11.4
    L.append("\n### 11.4 Teste completo (teste_tolerancia.py testa) só com as execuções estáveis\n")
    tmp = tempfile.mkdtemp(prefix="inst_")
    n = 0
    for c in CL:
        for g, e, i in E2[c]:
            if not i:
                shutil.copy(g, os.path.join(tmp, os.path.basename(g)))
                n += 1
    raiz = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raiz do repositorio
    saida = os.path.join(tmp, "_saida")
    r = subprocess.run([sys.executable, "-m", "malha_hex.analise.teste_tolerancia", "testa", "--dados", tmp, "--eps", str(eps), "--ref_nivel", "3",
                        "--metodo", metodo, "--saida", saida], capture_output=True, text=True, cwd=raiz)
    f = os.path.join(saida, "teste_tolerancia.json")
    if r.returncode or not os.path.exists(f):
        L.append(f"**ERRO ao rodar o teste: {r.stderr[-300:]}**\n")
    else:
        an = json.load(open(f, encoding="utf-8"))
        lin = []
        ok = []
        for c in CL:
            if c not in an:
                continue
            for op in A.OPS:
                o = an[c]["ops"][op]
                B = o["B"]
                v = bool(B["nao_inferior"])
                if v:
                    ok.append(f"{NM[c]} {op}")
                lin.append([NM[c], op, an[c]["n_exec"], _f(B["beta_medio"]), _f(B["ul_t"]), f"{o['crescimento_max_plausivel_pct']:.0f} %",
                            _f(o["A"]["rho_medio"], 2), _f(B["p_holm"], 4), "O(1) na tolerância" if v else "não demonstrado"])
        L.append(_tab(["classe", "operação", "execuções", "β médio", "limite sup.", "crescimento", "ρ médio", "p_Holm (B)", "veredito"], lin))
        L.append(f"\nO(1) demonstrado só com as execuções estáveis: {', '.join(ok) if ok else 'nenhuma combinação'}.\n")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dados", required=True)
    ap.add_argument("--eps", type=float, default=0.20)
    ap.add_argument("--R", type=int, default=8)
    ap.add_argument("--metodo", choices=["t", "bootstrap"], default="t")
    ap.add_argument("--md", default=None)
    a = ap.parse_args()
    txt = gera(a.dados, a.eps, a.R, metodo=a.metodo)
    if a.md:
        open(a.md, "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
