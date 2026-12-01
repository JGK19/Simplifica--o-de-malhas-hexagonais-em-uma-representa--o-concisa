"""Figuras do artigo. O desenho (estilo, eixos, marcadores, tamanhos, legendas) e o mesmo dos scripts que geraram as
figuras do artigo (grafico_tempo, grafico_limite_beta, grafico_memoria, grafico_razoes); so a origem dos dados mudou:
agora vem direto dos resultados da campanha. Grava PNG e PDF."""
import math
import os

from . import agrega
from .nucleo import NOME as NM, OPS, media

CL = ("dotted", "slots", "byte", "intkey", "floatkey", "numba", "sorted")
COR = dict(dotted="#2a78d6", slots="#eb6834", byte="#1baf7a", intkey="#e87ba4", floatkey="#008300", numba="#d4a017", sorted="#6250d6")
MK = dict(dotted="o", slots="s", byte="^", intkey="D", floatkey="v", numba="X", sorted="P")
LS = dict(dotted="-", slots="--", byte="-.", intkey="-", floatkey="--", numba="-", sorted=":")


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def _salva(fig, pasta, nome, dpi=300, **kw):
    os.makedirs(pasta, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(pasta, f"{nome}.{ext}"), dpi=dpi, **kw)
    return nome + ".png"


# ---------------------------------------------------------------- tempo_vs_N
def tempo_vs_N(c, pasta):
    plt = _plt()
    N = c.N()
    cls = [x for x in CL if x in c.classes]
    d = {cl: {op: [agrega._medias(agrega._ext_tempo(c, op))[cl][t] for t in range(len(N))] for op in OPS} for cl in cls}
    plt.rcParams.update({"font.size": 8, "axes.linewidth": 0.6, "font.family": "serif"})
    fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.9), sharey=True)
    for ax, op in zip(axs, OPS):
        for cl in cls:
            ax.plot(N, d[cl][op], color=COR[cl], marker=MK[cl], ls=LS[cl], lw=1.2, ms=3.6, mfc="white", mew=1.0, label=NM[cl])
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xlabel("faces na malha ($N$)")
        ax.set_title(op, fontsize=9)
        ax.grid(True, which="major", color="#dddddd", lw=0.5); ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axs[0].set_ylabel("tempo por operação ($\\mu$s)")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=len(cls), frameon=False, fontsize=7.5, handlelength=2.6, columnspacing=1.2, bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    r = _salva(fig, pasta, "tempo_vs_N", 300)
    plt.close(fig)
    return r


# ---------------------------------------------------------------- limite_beta
def limite_beta(c, est, pasta):
    import matplotlib.ticker
    plt = _plt()
    XMAX = 0.07
    d = est["teste"]
    cls = [x for x in CL if x in c.classes]
    plt.rcParams.update({"font.size": 10, "axes.linewidth": 0.8, "font.family": "sans-serif"})
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.3), sharey=True)
    delta = None
    for ax, op in zip(axs, OPS):
        for i, cl in enumerate(cls):
            o = d[cl]["ops"][op]; y = len(cls) - 1 - i; delta = o["delta"]
            if o["B"]["ul_t"] > XMAX:   # fora da escala: so o texto
                ax.annotate("fora da escala: $\\bar\\beta$ = %s, $U$ = %s" % (f"{o['B']['beta_medio']:.3f}".replace(".", ","), f"{o['B']['ul_t']:.3f}".replace(".", ",")),
                            (XMAX, y), xytext=(-4, 0), textcoords="offset points", ha="right", va="center", fontsize=7, color="#222")
                ax.plot([XMAX], [y], marker=">", color=COR[cl], ms=5, clip_on=False)
                continue
            ax.scatter(o["betas"], [y] * len(o["betas"]), s=9, color=COR[cl], alpha=0.35, linewidths=0, zorder=2)
            ax.plot([o["B"]["beta_medio"], o["B"]["ul_t"]], [y, y], color=COR[cl], lw=2, zorder=3)
            ax.plot([o["B"]["ul_t"]], [y], marker="|", color=COR[cl], ms=9, mew=2, zorder=3)
            ax.plot([o["B"]["beta_medio"]], [y], marker=MK[cl], color=COR[cl], ms=6, mec="white", mew=0.6, zorder=4)
        ax.axvline(delta, color="#444", ls="--", lw=1, zorder=1)
        ax.set_title(op, fontsize=9); ax.set_xlabel("inclinação $\\beta$ (ln $Y$ contra ln $N$)", fontsize=8)
        ax.set_xlim(0, XMAX); ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ",")))
        ax.grid(axis="x", color="#ddd", lw=0.5); ax.set_axisbelow(True)
        ax.tick_params(labelsize=8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axs[0].set_yticks(range(len(cls))); axs[0].set_yticklabels([NM[x] for x in reversed(cls)], fontsize=8)
    axs[0].annotate("$\\delta$ = %s" % f"{delta:.4f}".replace(".", ","), (delta, 3.5), xytext=(4, 0), textcoords="offset points", fontsize=8, va="center", annotation_clip=False)
    fig.tight_layout()
    r = _salva(fig, pasta, "limite_beta", 200)
    plt.close(fig)
    return r


# ---------------------------------------------------------------- memoria_total
def _serie_memoria(c, cl):
    """checkpoints do E1 de memoria na ordem em que foram gravados, media entre as execucoes (como no artigo)"""
    ex = c.memoria_bruta.get(cl) or []
    if not ex:
        return []
    comp = min(len(e) for e in ex)
    # os checkpoints intermediarios ("fino") nao medem os objetos: bytes_malha = getsizeof(F) + N x (bytes de objetos por face),
    # com esse custo por face medido nos checkpoints de fim de estagio da mesma execucao (como no artigo)
    const = []
    for e in ex:
        v = sorted((k["bytes_malha"] - k["getsizeof_F"]) / k["N"] for k in e if k.get("bytes_malha") is not None)
        const.append(v[len(v) // 2])
    out = []
    for k in range(comp):
        ls = []
        for e, cst in zip(ex, const):
            ck = e[k]
            bm = ck["bytes_malha"] if ck.get("bytes_malha") is not None else ck["getsizeof_F"] + ck["N"] * cst
            ls.append((ck["N"], bm))
        out.append(dict(N=media([x[0] for x in ls]), malha_bytes=media([x[1] for x in ls]), fase=ex[0][k]["fase"], fino=bool(ex[0][k].get("fino"))))
    return out


def _pos(n, lmin, lmax, subida):
    f = (math.log10(n) - lmin) / (lmax - lmin)
    return f if subida else 2.0 - f


def memoria_total(c, pasta):
    """eixo x composto, na ordem do tempo: metade esquerda = subida (N de pequeno ao maximo, log), metade direita = descida
    (N do maximo de volta ao pequeno, log, espelhada); o maximo fica no centro. Subida: marcador cheio; descida: vazado."""
    plt = _plt()
    dados = {cl: _serie_memoria(c, cl) for cl in CL if cl in c.classes}
    dados = {k: v for k, v in dados.items() if v}
    ns = [p["N"] for pts in dados.values() for p in pts]
    lmin, lmax = math.log10(min(ns)), math.log10(max(ns))
    plt.rcParams.update({"font.size": 8, "axes.linewidth": 0.6, "font.family": "serif"})
    fig, ax = plt.subplots(figsize=(6.4, 3.1))
    for cl in CL:
        if cl not in dados:
            continue
        pts = dados[cl]
        n = [p["N"] for p in pts]
        pico = n.index(max(n))
        x = [_pos(v, lmin, lmax, a <= pico) for a, v in enumerate(n)]
        y = [p["malha_bytes"] / 1e6 for p in pts]
        denso = any(p.get("fino") for p in pts)
        ms = 2.5 if denso else 6
        ax.plot(x, y, "-", color=COR[cl], lw=1.4, zorder=2)
        ax.plot(x[:pico + 1], y[:pico + 1], MK[cl], color=COR[cl], ms=ms, ls="none", zorder=3, label=NM[cl])
        ax.plot(x[pico + 1:], y[pico + 1:], MK[cl], color=COR[cl], mfc="white", ms=ms, ls="none", zorder=3)
        passo = max(1, len(x) // 14)
        for a in range(0, len(x) - 1, passo):
            b = min(a + passo, len(x) - 1)
            ax.annotate("", xy=(x[b], y[b]), xytext=(x[a], y[a]), zorder=2,
                        arrowprops=dict(arrowstyle="-|>", color=COR[cl], lw=0, mutation_scale=9, shrinkA=7, shrinkB=7))
    ax.axvline(1.0, color="gray", ls=":", lw=1)
    ks = [k for k in range(int(math.ceil(lmin)), int(math.floor(lmax)) + 1) if (k - lmin) / (lmax - lmin) < 0.94]
    pos = [(k - lmin) / (lmax - lmin) for k in ks]
    ticks = pos + [1.0] + [2.0 - q for q in reversed(pos)]
    mant = max(ns) / 10 ** math.floor(math.log10(max(ns)))
    rot = [f"$10^{{{k}}}$" for k in ks] + [f"$N_{{máx}}$\n$\\approx {mant:.1f}\\times10^{{{math.floor(math.log10(max(ns)))}}}$".replace(".", "{,}")] + [f"$10^{{{k}}}$" for k in reversed(ks)]
    ax.set_xticks(ticks)
    ax.set_xticklabels(rot)
    ax.set_xlim(-0.03, 2.03)
    ax.set_xlabel("faces na malha ($N$, escala log), na ordem do tempo: subida $\\rightarrow$ máximo $\\rightarrow$ descida")
    ax.set_ylabel("memória total da malha (MB)")
    ax.grid(True, axis="y", alpha=0.3)
    ax.grid(True, axis="x", alpha=0.15)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.plot([], [], "o", color="k", ms=6, ls="none", label="subida (cheio)")
    ax.plot([], [], "o", color="k", mfc="white", ms=6, ls="none", label="descida (vazado)")
    ax.legend(fontsize=7, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4, handlelength=1.2, columnspacing=1.2)
    fig.tight_layout()
    r = _salva(fig, pasta, "memoria_total", 300, bbox_inches="tight")
    plt.close(fig)
    return r


# ---------------------------------------------------------------- razoes_vs_N
def razoes_vs_N(c, pasta):
    import matplotlib.ticker
    plt = _plt()
    e3 = agrega.e3_por_estagio(c)
    e1 = agrega.e1_tempo(c)
    fr = agrega._medias_regime(c, "simplify", "frio")
    N1 = {}
    for cl in c.classes:
        acc = {}
        for e in c.e1[cl]:
            for s in e["d"]["subida"]:
                acc.setdefault(s["estagio"], []).append(s["N"])
        N1[cl] = {t: media(v) for t, v in acc.items()}
    cls = [x for x in CL if x in c.classes]
    plt.rcParams.update({"font.size": 8, "axes.linewidth": 0.6, "font.family": "sans-serif"})
    PAIN = (("simp_split", "(a) $\\mathit{simplify}/\\mathit{split}$ (E3)", 0.2, 1),
            ("descida", "(b) descida / $\\mathit{simplify}$ frio (E1/E2)", 0.4, 1),
            ("ablacao", "(c) sem / com $\\Lambda$ (E3)", 0.05, 2))
    fig, axs = plt.subplots(1, 3, figsize=(7.4, 2.9))
    for ax, (col, tit, passo, nd) in zip(axs, PAIN):
        for cl in cls:
            if col == "descida":
                ts = [t for t in sorted(e1[cl]) if e1[cl][t][1] and fr[cl].get(t)]
                x = [N1[cl][t] for t in ts]; y = [e1[cl][t][1] / fr[cl][t] for t in ts]
            else:
                ts = sorted(e3[cl])
                x = [e3[cl][t]["N"] for t in ts]; y = [e3[cl][t]["razao" if col == "simp_split" else "abl"] for t in ts]
            ax.plot(x, y, ls=LS[cl], marker=MK[cl], color=COR[cl], ms=3.5, lw=1.1, label=NM[cl])
        ax.axhline(1.0, color="#888", lw=0.7, ls="-", zorder=0)
        ax.set_xscale("log"); ax.set_title(tit, fontsize=7.5)
        ax.set_xlabel("faces na malha ($N$)", fontsize=7.5); ax.tick_params(labelsize=7)
        ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(passo))
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _, nd=nd: f"{v:.{nd}f}".replace(".", ",")))
        ax.grid(color="#ddd", lw=0.4); ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axs[2].set_ylim(0.85, 1.1)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=len(cls), fontsize=7, frameon=False, handlelength=2.2, columnspacing=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    r = _salva(fig, pasta, "razoes_vs_N", 220)
    plt.close(fig)
    return r