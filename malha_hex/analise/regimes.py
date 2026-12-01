"""
regimes.py -- analise SEPARADA dos regimes frio e quente (secao do artigo sobre regimes).
NAO entra no artigo; guarda o que a campanha mediu para o caso de se decidir olhar os regimes depois.

Cada lote de sondas.lote_par e do tipo A (splits frios, simplifys quentes) ou B (simplifys frios, splits quentes). Frio = 1o acesso
as faces, com a cache expulsa antes; quente = 2o acesso, logo apos o primeiro. O valor "padrao" (ns_split, ns_simplify) e a media dos
dois lotes de cada malha numa rodada, isto e, (frio + quente) / 2: e o que o artigo e o teste_tolerancia.py usam.

Uso:  python -m malha_hex.analise.regimes --dados resultados/<campanha> [--tab PASTA_COM_e1_tempo.csv]
      (ou import analise_frio_quente; analise_frio_quente.gera(dados, tab) -> texto Markdown)
Campanhas anteriores a mudanca nao tem as celulas: a secao diz isso e termina.
So usa a biblioteca padrao e teste_tolerancia.
"""
import argparse
import csv
import glob
import json
import math
import os
import statistics

from malha_hex.analise import teste_tolerancia as A

CL = ("dotted", "slots", "byte", "intkey", "floatkey", "numba", "sorted")
NM = dict(dotted="Dotted", slots="Slots", byte="Byte", intkey="IntKey", floatkey="FloatKey", numba="Numba", sorted="Sorted")
REG = ("frio", "quente", "media")
ROT = dict(frio="frio", quente="quente", media="padrão (média)")


def _f(x, n=3):
    return "—" if x is None else f"{x:.{n}f}".replace(".", ",")


def _mil(x, n=0):
    return "—" if x is None else f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _tab(cab, linhas):
    s = "| " + " | ".join(cab) + " |\n|" + "|".join(["---"] * len(cab)) + "|\n"
    for l in linhas:
        s += "| " + " | ".join(str(c) for c in l) + " |\n"
    return s


def _media(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def _campo(op, reg):
    return f"ns_{op}" if reg == "media" else f"ns_{op}_{reg}"


def _carrega(dados, padrao):
    out = []
    for g in A.achar(dados, padrao):
        try:
            d = json.load(open(g, encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        out.append(d.get("dados", d))
    return out


def serie(exe, op, reg):
    """Por estagio: N, y = media(alvo)/media(controle) na celula pedida, e as medias brutas (ns)."""
    campo = _campo(op, reg)
    out = []
    for s in exe.get("estagios", []):
        L = s.get("lotes") or []
        a = _media([l["alvo"].get(campo) for l in L])
        c = _media([l["controle"].get(campo) for l in L])
        if a is None or c is None or a <= 0 or c <= 0:
            continue
        out.append(dict(N=s["N"], y=a / c, a=a, c=c))
    return out


def _beta_rho(sr):
    if len(sr) < 3:
        return None, None
    x = [math.log(p["N"]) for p in sr]
    y = [math.log(p["y"]) for p in sr]
    return A.inclinacao(x, y), A.spearman([p["N"] for p in sr], [p["y"] for p in sr])


def _tem_celulas(exes):
    for e in exes:
        for s in e.get("estagios", []):
            for l in s.get("lotes") or []:
                return "ns_split_frio" in (l.get("alvo") or {})
    return False


def _estat(exes, op, reg):
    br = [_beta_rho(serie(e, op, reg)) for e in exes]
    b = [x[0] for x in br if x[0] is not None]
    r = [x[1] for x in br if x[1] is not None]
    if not b:
        return None
    return dict(n=len(b), beta=sum(b) / len(b), sd=statistics.stdev(b) if len(b) > 1 else None,
                rho=sum(r) / len(r) if r else None)


def _bruto_por_estagio(exes, op, reg):
    """Media entre execucoes, por indice de estagio, de (N, tempo bruto do alvo em ns)."""
    por = {}
    for e in exes:
        for i, p in enumerate(serie(e, op, reg)):
            por.setdefault(i, []).append((p["N"], p["a"]))
    return [(sum(n for n, _ in v) / len(v), sum(a for _, a in v) / len(v)) for i, v in sorted(por.items())]


_FALHAS = []


def _teste_o1_por_regime(dados, eps=0.20, ref_nivel=3):
    """Roda o MESMO teste da secao 2 (teste_tolerancia testa) sobre copias dos JSON do E2 em que ns_split/ns_simplify do alvo e do controle
    sao trocados pela celula do regime (frio ou quente). Devolve {regime: {(classe, op): (beta, ul_t, cresc_pct, nao_inferior)}}."""
    import shutil
    import subprocess
    import sys
    import tempfile
    raiz_repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raiz do repositorio
    out = {}
    _FALHAS.clear()
    for reg in ("frio", "quente"):
        tmp = tempfile.mkdtemp(prefix="fq_" + reg + "_", dir=os.getcwd())  # dentro da pasta de trabalho (evita %TEMP% com acentos/antivirus no Windows)
        n = 0
        for g in A.achar(dados, "e2_*_*_tempo.json"):
            d = json.load(open(g, encoding="utf-8"))
            raiz = d.get("dados", d)
            ok = True
            for s in raiz.get("estagios", []):
                for l in s.get("lotes") or []:
                    for lado in ("alvo", "controle"):
                        for op in ("split", "simplify"):
                            v = l[lado].get(f"ns_{op}_{reg}")
                            if v is None:
                                ok = False
                            else:
                                l[lado][f"ns_{op}"] = v
            if ok:
                json.dump(d, open(os.path.join(tmp, os.path.basename(g)), "w", encoding="utf-8"))
                n += 1
        if not n:
            _FALHAS.append(f"{reg}: nenhum JSON do E2 com as celulas ns_*_{reg} em {dados} (padrao e2_*_*_tempo.json)")
            shutil.rmtree(tmp, ignore_errors=True)
            continue
        saida = os.path.join(tmp, "saida")
        r = subprocess.run([sys.executable, "-m", "malha_hex.analise.teste_tolerancia", "testa", "--dados", tmp, "--eps", str(eps),
                            "--ref_nivel", str(ref_nivel), "--saida", saida], capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env=dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1"), cwd=raiz_repo)
        f = os.path.join(saida, "teste_tolerancia.json")
        if r.returncode or not os.path.exists(f):
            _FALHAS.append(f"{reg}: teste_tolerancia testa terminou com codigo {r.returncode} ({n} JSON em {tmp}); fim da saida: " + ((r.stdout or "") + (r.stderr or ""))[-600:].replace("\n", " | "))
            continue
        an = json.load(open(f, encoding="utf-8"))
        out[reg] = {}
        for c in an:
            for op, o in an[c]["ops"].items():
                B = o["B"]
                out[reg][(c, op)] = (B["beta_medio"], B["ul_t"], o["crescimento_max_plausivel_pct"], bool(B["nao_inferior"]), o["A"]["rho_medio"], o["A"]["p"])
        shutil.rmtree(tmp, ignore_errors=True)
    return out


def gera(dados, tab=None):
    L = ["## 9. Frio e quente, separados (análise descritiva; não vai para o artigo)\n",
         "Gerado por `regimes.py`. Frio: primeiro acesso às faces, com a cache expulsa antes. Quente: segundo acesso, logo após o primeiro. "
         "O valor padrão do artigo é a média dos dois. Em cada malha e rodada há um lote que começa pelos splits (splits frios, simplify quentes) "
         "e um que começa pelos simplify (simplify frios, splits quentes); cada célula tem, portanto, metade dos lotes.\n"]
    E2 = {c: [e for e in _carrega(dados, f"e2_{c}_*_tempo.json")] for c in CL}
    E3 = {c: _carrega(dados, f"e3_{c}_*_x*.json") for c in CL}
    AA = {c: _carrega(dados, f"aa_{c}_*_isolado.json") for c in CL}
    n_com = sum(1 for c in CL for e in E2[c] if _tem_celulas([e]))
    n_tot = sum(len(E2[c]) for c in CL)
    L.append(f"Execuções do E2 com as células frio/quente: **{n_com}/{n_tot}**.\n")
    if not n_com:
        L.append("Esta campanha é anterior à separação em lotes de dois tipos: não há células frio/quente nos JSON. Nada a analisar.\n")
        return "\n".join(L) + "\n"

    # ------------------------------------------------------------ 9.1 beta por regime (E2)
    L.append("### 9.1 Inclinação β e correlação ρ por regime (E2, Y = alvo/controle da mesma célula)\n")
    L.append("β médio entre as execuções (± desvio-padrão entre execuções); ρ = correlação de postos média; crescimento = (Nmax/Nmin)^β − 1. "
             "Descritivo: sem teste de hipótese.\n")
    lin = []
    for c in CL:
        if not E2[c]:
            continue
        Ns = _bruto_por_estagio(E2[c], "split", "media")
        razN = (Ns[-1][0] / Ns[0][0]) if len(Ns) > 1 else None
        for op in ("split", "simplify"):
            row = [NM[c], op, len(E2[c])]
            for reg in REG:
                s = _estat(E2[c], op, reg)
                if s is None:
                    row += ["—", "—", "—"]
                    continue
                cresc = (razN ** s["beta"] - 1) * 100 if razN else None
                row += [f"{_f(s['beta'])} ± {_f(s['sd'])}" if s["sd"] is not None else _f(s["beta"]), _f(s["rho"], 2), f"{cresc:+.0f} %" if cresc is not None else "—"]
            lin.append(row)
    cab = ["classe", "operação", "exec."]
    for reg in REG:
        cab += [f"β {ROT[reg]}", f"ρ {ROT[reg]}", f"cresc. {ROT[reg]}"]
    L.append(_tab(cab, lin))

    # ------------------------------------------------------------ 9.2 tempos brutos e razoes
    L.append("\n### 9.2 Tempo bruto do alvo (µs por operação, média das execuções) no menor e no maior N, e razão frio/quente\n")
    lin = []
    for c in CL:
        if not E2[c]:
            continue
        for op in ("split", "simplify"):
            fr = _bruto_por_estagio(E2[c], op, "frio")
            qu = _bruto_por_estagio(E2[c], op, "quente")
            if not fr or not qu:
                continue
            lin.append([NM[c], op, _mil(fr[0][0]), _f(fr[0][1] / 1e3, 2), _f(qu[0][1] / 1e3, 2), _f(fr[0][1] / qu[0][1], 2),
                        _mil(fr[-1][0]), _f(fr[-1][1] / 1e3, 2), _f(qu[-1][1] / 1e3, 2), _f(fr[-1][1] / qu[-1][1], 2)])
    L.append(_tab(["classe", "operação", "N menor", "frio", "quente", "frio/quente", "N maior", "frio", "quente", "frio/quente"], lin))
    L.append("\nRazão simplify/split em cada regime (tempo bruto do alvo):\n")
    lin = []
    for c in CL:
        if not E2[c]:
            continue
        r = {}
        for reg in REG:
            sp = _bruto_por_estagio(E2[c], "split", reg)
            sm = _bruto_por_estagio(E2[c], "simplify", reg)
            if sp and sm:
                r[reg] = (sm[0][1] / sp[0][1], sm[-1][1] / sp[-1][1])
        if r:
            lin.append([NM[c]] + [f"{_f(r[g][0], 2)} → {_f(r[g][1], 2)}" if g in r else "—" for g in REG])
    L.append(_tab(["classe"] + [f"simplify/split {ROT[g]} (menor N → maior N)" for g in REG], lin))

    # ------------------------------------------------------------ 9.3 E3 ablacao e cache fria
    L.append("\n### 9.3 E3: ablação de `on_lattice` e variante de cache fria, por regime\n")
    L.append("Razão = tempo com `on_lattice` sempre verdadeiro / tempo normal, no simplify (média entre estágios e execuções; 1 = sem custo detectável). "
             "A variante de cache fria (cache expulsa também entre o split e o simplify) tem as duas operações frias.\n")
    lin = []
    for c in CL:
        if not E3[c]:
            continue
        ab = {"frio": [], "quente": []}
        raz_f, raz_q, fr_sp, fr_sm = [], [], [], []
        for e in E3[c]:
            for s in e.get("estagios", []):
                Ls = s.get("lotes") or []
                if not Ls or "ns_simplify_frio" not in (Ls[0].get("normal") or {}):
                    continue
                for reg in ("frio", "quente"):
                    a = _media([l["abl"].get(f"ns_simplify_{reg}") for l in Ls])
                    n = _media([l["normal"].get(f"ns_simplify_{reg}") for l in Ls])
                    if a and n:
                        ab[reg].append(a / n)
                sf, sq = _media([l["normal"].get("ns_simplify_frio") for l in Ls]), _media([l["normal"].get("ns_simplify_quente") for l in Ls])
                pf, pq = _media([l["normal"].get("ns_split_frio") for l in Ls]), _media([l["normal"].get("ns_split_quente") for l in Ls])
                if sf and pf:
                    raz_f.append(sf / pf)
                if sq and pq:
                    raz_q.append(sq / pq)
                if Ls[0].get("fria"):
                    fs = _media([l["fria"].get("ns_split_frio") for l in Ls]); fm = _media([l["fria"].get("ns_simplify_frio") for l in Ls])
                    if fs and fm:
                        fr_sp.append(fm / fs)
        if not (raz_f or raz_q):
            continue
        lin.append([NM[c], _f(_media(ab["frio"]), 2), _f(_media(ab["quente"]), 2), _f(_media(raz_f), 2), _f(_media(raz_q), 2), _f(_media(fr_sp), 2)])
    L.append(_tab(["classe", "ablação, simplify frio", "ablação, simplify quente", "simplify/split frio", "simplify/split quente",
                   "simplify/split (cache fria, os dois frios)"], lin))

    # ------------------------------------------------------------ 9.4 A/A por regime (piso de ruido)
    L.append("\n### 9.4 A/A por regime: dispersão de β sob a hipótese nula\n")
    L.append("Malha falsa-alvo contra controle, ambas do mesmo tamanho: o verdadeiro β é zero. β médio, desvio-padrão entre execuções e maior |β|.\n")
    lin = []
    for c in CL:
        if not AA[c] or not _tem_celulas(AA[c]):
            continue
        for op in ("split", "simplify"):
            row = [NM[c], op, len(AA[c])]
            for reg in REG:
                bs = [b for b in (_beta_rho(serie(e, op, reg))[0] for e in AA[c]) if b is not None]
                row.append(f"{_f(sum(bs) / len(bs), 4)} / {_f(statistics.stdev(bs), 4) if len(bs) > 1 else '—'} / {_f(max(abs(x) for x in bs), 4)}" if bs else "—")
            lin.append(row)
    L.append(_tab(["classe", "operação", "exec."] + [f"β médio / dp / máx|β| {ROT[g]}" for g in REG], lin))

    # ------------------------------------------------------------ 9.5 E1 descida x E2 simplify frio/quente
    csv_e1 = os.path.join(tab, "e1_tempo.csv") if tab else None
    if csv_e1 and os.path.exists(csv_e1):
        L.append("\n### 9.5 Descida do E1 contra o simplify do E2 frio e quente (µs por operação)\n")
        L.append("A descida lê faces antigas, que não foram tocadas há muito: o regime comparável do E2 é o frio. Razão descida/E2 no menor e no maior N.\n")
        rows = list(csv.DictReader(open(csv_e1, encoding="utf-8")))
        lin = []
        for c in CL:
            col = f"{NM[c]}_descida"
            if not E2[c] or not rows or col not in rows[0]:
                continue
            fr = _bruto_por_estagio(E2[c], "simplify", "frio")
            qu = _bruto_por_estagio(E2[c], "simplify", "quente")
            if not fr or len(fr) != len(rows):
                continue
            for i in (0, len(rows) - 1):
                d = float(rows[i][col])
                lin.append([NM[c], _mil(float(rows[i]["N"])), _f(d, 2), _f(fr[i][1] / 1e3, 2), _f(qu[i][1] / 1e3, 2), _f(d / (fr[i][1] / 1e3), 2), _f(d / (qu[i][1] / 1e3), 2)])
        L.append(_tab(["classe", "N", "descida E1", "E2 frio", "E2 quente", "descida/frio", "descida/quente"], lin))

    # ------------------------------------------------------------ 9.6 teste formal de O(1) por regime
    L.append("\n### 9.6 Teste de O(1) por regime (mesmo critério da seção 2: ε = 20 %, limite superior unilateral de 95 %)\n")
    L.append("O mesmo `teste_tolerancia testa`, aplicado a cópias do E2 em que o tempo do alvo e o do controle são os da célula frio ou quente. "
             "A coluna padrão é a da seção 2. Descritivo: o critério foi definido para o tempo padrão (média), não para cada regime.\n")
    try:
        tr = _teste_o1_por_regime(dados)
    except Exception as ex:  # noqa: BLE001
        tr = {}
        L.append(f"**ERRO ao rodar o teste por regime: {ex}**\n")
    for msg in _FALHAS:
        L.append(f"**AVISO (teste por regime): {msg}**\n")
    if tr:
        def leitura(x):
            if not x:
                return "—"
            if not x[3]:
                return "não demonstrado"
            return "constante" if x[5] >= 0.05 else "cresce, dentro da tolerância"
        lin = []
        for c in CL:
            for op in ("split", "simplify"):
                row = [NM[c], op]
                for reg in ("frio", "quente"):
                    x = tr.get(reg, {}).get((c, op))
                    row += [f"{_f(x[0])} / {_f(x[1])} / {x[2]:.0f} %" if x else "—",
                            f"{_f(x[4], 2)} ({'p<0,0001' if x[5] < 1e-4 else 'p=' + _f(x[5], 3)})" if x else "—", leitura(x)]
                lin.append(row)
        L.append(_tab(["classe", "operação", "frio: β / limite sup. / crescimento", "frio: ρ̄ (p do teste A)", "frio: leitura",
                       "quente: β / limite sup. / crescimento", "quente: ρ̄ (p do teste A)", "quente: leitura"], lin))
        L.append("\nLeitura: **constante** = teste B aprovado (limite superior de β abaixo de δ, com Holm) e teste A sem associação (p ≥ 0,05); "
                 "**cresce, dentro da tolerância** = B aprovado, mas A significativo; **não demonstrado** = B não aprovado.\n")
        ql = [f"{NM[c]} {op}" for (c, op), x in sorted(tr.get("quente", {}).items()) if x[3] and x[5] >= 0.05]
        qc = [f"{NM[c]} {op}" for (c, op), x in sorted(tr.get("quente", {}).items()) if x[3] and x[5] < 0.05]
        fl = [f"{NM[c]} {op}" for (c, op), x in sorted(tr.get("frio", {}).items()) if x[3] and x[5] >= 0.05]
        fc = [f"{NM[c]} {op}" for (c, op), x in sorted(tr.get("frio", {}).items()) if x[3] and x[5] < 0.05]
        L.append(f"\nRegime **quente**: constante em {', '.join(ql) if ql else 'nenhuma combinação'}; cresce dentro da tolerância em {', '.join(qc) if qc else 'nenhuma'}. "
                 f"Regime **frio**: constante em {', '.join(fl) if fl else 'nenhuma combinação'}; cresce dentro da tolerância em {', '.join(fc) if fc else 'nenhuma'}.\n")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dados", required=True)
    ap.add_argument("--tab", default=None, help="pasta com e1_tempo.csv (pasta do e1_tempo.csv)")
    ap.add_argument("--md", default=None)
    a = ap.parse_args()
    txt = gera(a.dados, a.tab)
    if a.md:
        open(a.md, "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
