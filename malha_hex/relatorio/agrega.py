"""Tabelas N x classe (e outras agregacoes simples) a partir de `Campanha`. Nenhuma estatistica inferencial aqui."""
from collections import defaultdict

from ..analise import teste_tolerancia as T
from .nucleo import CLASSES, NOME, OPS, Tabela, media, media_dp, milhar, pt


# ------------------------------------------------------------------ extratores {classe: {estagio: [valores]}}
def _ext_tempo(c, op, norm=False):
    """tempo padrao (media dos regimes) do alvo em us, ou Y=alvo/controle (norm=True), por execucao e estagio"""
    out = {}
    for cl, exes in c.e2.items():
        acc = defaultdict(list)
        for e in exes:
            for p in T.serie(e, op, norm=norm):
                acc[p["estagio"]].append(p["y"] if norm else p["y_raw"] / 1000.0)
        out[cl] = dict(acc)
    return out


def _ext_regime(c, op, reg):
    """tempo do alvo no regime `reg` ('frio'|'quente') em us"""
    def f(s, e):
        L = s.get("lotes") or []
        v = media([l["alvo"].get(f"ns_{op}_{reg}") for l in L])
        return v / 1000.0 if v else None
    return c.exec_por_estagio(f)


def _ext_aa(c, op):
    out = {}
    for cl in c.classes:
        acc = defaultdict(list)
        for e in [x for x in c.aa if x["classe"] == cl]:
            for p in T.serie(e, op):
                acc[p["estagio"]].append(p["y"])
        out[cl] = dict(acc)
    return out


def _ext_estr(c, campo):
    """campo do E2 estrutural (uma execucao por classe): {classe: {estagio: [valor]}}"""
    return {cl: {s["estagio"]: [campo(s)] for s in est if campo(s) is not None} for cl, est in c.estrutural.items()}


def _medias(mat):
    return {cl: {t: media(v) for t, v in d.items()} for cl, d in mat.items()}


def _estagios(mat):
    return sorted({t for d in mat.values() for t in d})


def _fmt_slots(v):
    """posicoes da tabela: o valor (mais comum); '*' quando as execucoes divergem"""
    from collections import Counter
    k = Counter(v).most_common()
    return milhar(k[0][0]) + ("" if len(k) == 1 else f" *({len(v)} exec.: " + ", ".join(f"{milhar(a)}×{n}" for a, n in k) + ")")


def tabela_nxc(c, id, titulo, mat, nd=2, media_e_dp=True, origem="", atende=(), secao="", destaque=None, classes=None, notas=(), fmt=None):
    """linhas = estagios (com N medio); colunas = classes; celula = 'media (dp)' entre execucoes"""
    classes = [x for x in (classes or c.classes) if x in mat]
    N = c.N()
    est = _estagios({k: mat[k] for k in classes})
    lin = []
    for t in est:
        row = [str(t + 1), milhar(N[t])]
        for cl in classes:
            v = mat[cl].get(t)
            row.append("—" if not v else (fmt(v) if fmt else media_dp(v, nd) if media_e_dp else pt(media(v), nd)))
        lin.append(row)
    tb = Tabela(id, titulo, ["Estágio", "N"] + [NOME[x] for x in classes], lin, origem, list(atende), secao=secao, notas=list(notas))
    if destaque:
        tb.destaque = destaque(est, classes, mat)
    return tb


def tabela_derivada(c, id, titulo, med, nd=2, origem="", atende=(), secao="", classes=None, destaque=None, notas=()):
    """como `tabela_nxc`, mas a partir de {classe: {estagio: numero}} ja calculado"""
    return tabela_nxc(c, id, titulo, {cl: {t: [v] for t, v in d.items() if v is not None} for cl, d in med.items()}, nd=nd,
                      media_e_dp=False, origem=origem, atende=atende, secao=secao, classes=classes, destaque=destaque, notas=notas)


# ------------------------------------------------------------------ E3 e E1
def e3_por_estagio(c):
    """{classe: {estagio: dict(N, split_us, simplify_us, razao, abl, fria, ac_split, ac_simplify)}} media entre execucoes"""
    out = {}
    for cl, exes in c.e3.items():
        por = defaultdict(list)
        for e in exes:
            for s in e["estagios"]:
                L = s["lotes"]
                if not L:
                    continue
                sp = media([l["normal"]["ns_split"] for l in L]); sm = media([l["normal"]["ns_simplify"] for l in L])
                ab = media([l["abl"]["ns_simplify"] for l in L]) if L[0].get("abl") else None
                fr = media([l["fria"]["ns_simplify"] for l in L]) if L[0].get("fria") else None
                est = s.get("estrutural") or {}
                por[s["estagio"]].append(dict(N=s["N"], split_us=sp / 1e3, simplify_us=sm / 1e3, razao=sm / sp,
                                              abl=ab / sm if ab else None, fria=fr / sm if fr else None,
                                              ac_split=(est.get("split") or {}).get("media"),
                                              ac_simplify=(est.get("simplify") or {}).get("media")))
        out[cl] = {t: {k: media([r[k] for r in v]) for k in v[0]} for t, v in por.items()}
    return out


def e1_tempo(c):
    """{classe: {estagio: (subida us/op, descida us/op)}} media entre execucoes"""
    def us(lotes):
        n = sum(a for a, _ in lotes)
        return sum(b for _, b in lotes) / n / 1e3 if n else None
    out = {}
    for cl, exes in c.e1.items():
        acc = defaultdict(lambda: ([], []))
        for e in exes:
            sub = {s["estagio"]: s for s in e["d"]["subida"]}
            for x in e["d"]["descida"]:
                i = x["estagio"]
                acc[i][0].append(us(sub[i].get("lotes_ns") or []) if i in sub else None)
                acc[i][1].append(us(x["lotes_ns"]))
        out[cl] = {i: (media(a), media(b)) for i, (a, b) in acc.items()}
    return out


def _medias_regime(c, op, reg):
    return _medias(_ext_regime(c, op, reg))


# ------------------------------------------------------------------ catalogo de tabelas
def tabelas_basicas(c):
    """Tabelas do curto e do longo que dependem so de agregacao (sem inferencia)."""
    TB = []
    N = c.N()
    nes = len(N)
    # --- E-6.2a e E-6.2b
    nn = c.n_por_estagio()
    lin = []
    for t in sorted(nn):
        v = nn[t]
        lin.append([str(t + 1), milhar(media(v)), milhar(min(v)), milhar(max(v)), pt(100 * (max(v) - min(v)) / media(v), 2)])
    lin.append(["razão N̄máx/N̄mín", pt(N[-1] / N[0], 0), "", "", ""])
    TB.append(Tabela("E-6.2a", "Tamanho N de cada estágio", ["Estágio", "N médio", "N mínimo", "N máximo", "Variação (%)"], lin,
                     origem="`estagios[].N` de todos os arquivos `e2_*_tempo*.json` (7 classes × execuções).",
                     atende=["12 estágios de 43 a ≈792 mil faces", "razão ≈1,8×10⁴", "N idêntico nos seis primeiros e variação < 1% nos seis últimos"],
                     destaque={(len(lin) - 1, 1)}, secao="6.2"))
    ref = c.classes[0]
    acc = defaultdict(lambda: defaultdict(list))
    for e in c.e2[ref]:
        for s in e["estagios"]:
            a = acc[s["estagio"]]
            a["nivel"].append(s["nivel"]); a["ops"].append(s["ops_feitas"])
            a["forc"].append(100 * s["ops_forcadas"] / s["ops_feitas"] if s["ops_feitas"] else 0)
            a["pm"].append(s["prof_media"]); a["px"].append(s["prof_max"])
    lin = [[str(t + 1), milhar(N[t]), pt(media(a["nivel"]), 0), milhar(media(a["ops"])), pt(media(a["forc"]), 1), pt(media(a["pm"]), 2), pt(media(a["px"]), 0)]
           for t, a in sorted(acc.items())]
    TB.append(Tabela("E-6.2b", f"Composição de cada estágio (classe {NOME[ref]}; o crescimento é o mesmo nas outras)",
                     ["Estágio", "N", "Nível", "Operações feitas", "Forçadas (%)", "Profundidade média", "Profundidade máxima"], lin,
                     origem=f"`nivel`, `ops_feitas`, `ops_forcadas`, `prof_media`, `prof_max` do E2 de {NOME[ref]}, média entre as execuções.",
                     atende=["nível concluído nos seis primeiros; incompleto depois (limite de 20.000)", "o último estágio atinge a escala 12 (a tabela mostra nível e profundidade máxima)"],
                     secao="6.2"))
    # --- Y e A/A
    for op in OPS:
        TB.append(tabela_nxc(c, f"E-6.4a-{op}", f"Razão Y = T_M/T_C do {op} (alvo/controle), por tamanho", _ext_tempo(c, op, True), 3,
                             origem="E2: `lotes[].alvo.ns_<op>` / `lotes[].controle.ns_<op>`, por execução e estágio (tempo padrão).",
                             atende=["Y é a variável analisada"], secao="6.4"))
    for op in OPS:
        TB.append(tabela_nxc(c, f"E-6.5g-{op}", f"A/A: Y do {op} por tamanho (controle contra controle)", _ext_aa(c, op), 3,
                             origem="A/A: `aa_*_isolado.json`, 30 execuções por classe.", atende=["no A/A, Y não depende de N"], secao="6.5"))
    # --- tempos (7.2)
    for op, ident in (("split", "a"), ("simplify", "b")):
        TB.append(tabela_nxc(c, f"E-7.2{ident}", f"Tempo do {op} (µs por operação, tempo padrão = média dos regimes frio e quente)", _ext_tempo(c, op), 2,
                             origem="E2: `lotes[].alvo.ns_<op>` do alvo, média dos lotes, convertido para µs; célula = média (dp) entre as 8 execuções.",
                             atende=["tempos em µs citados na Seção 7.2 e na Conclusão"], secao="7.2"))
    med = {op: _medias(_ext_tempo(c, op)) for op in OPS}
    for op in OPS:
        r43 = {cl: {t: (v / med[op][cl][0]) for t, v in d.items()} for cl, d in med[op].items()}
        rant = {cl: {t: (v / d[t - 1]) for t, v in d.items() if t > 0} for cl, d in med[op].items()}
        TB.append(tabela_derivada(c, f"E-7.2c1-{op}", f"{op}: tempo no estágio sobre o tempo com 43 faces", r43, 2,
                                  origem="Razão das médias de E-7.2a/b.", atende=["crescimento de 11,4 a 16,6 vezes; ×15,7/×13,2 (Byte)", "IntKey e FloatKey ×1,1–1,3"], secao="7.2"))
        TB.append(tabela_derivada(c, f"E-7.2c2-{op}", f"{op}: tempo no estágio sobre o do estágio anterior", rant, 2,
                                  origem="Razão das médias de E-7.2a/b entre estágios consecutivos.", atende=["entre 8.313 e 32.999: split ×1,89–2,13; simplify ×1,5–1,7"], secao="7.2"))
    # máximo local
    lin = []
    for cl in c.classes:
        row = [NOME[cl]]
        for op in OPS:
            d = med[op][cl]; t = max(d, key=d.get)
            row += [milhar(N[t]), pt(d[t], 2)]
        lin.append(row)
    TB.append(Tabela("E-7.2d", "Máximo do tempo médio ao longo dos estágios", ["Classe", "split: N do máximo", "split: µs", "simplify: N do máximo", "simplify: µs"], lin,
                     origem="Máximo, entre os 12 estágios, das médias de E-7.2a/b.", atende=["máximo local do split de IntKey/FloatKey em 32.999 faces", "máximo de Dotted/Slots/Byte em ≈639 mil e queda no último"], secao="7.2"))
    # postos e ultrapassagem sobre a Sorted
    for op in OPS:
        rk = {cl: {} for cl in c.classes}
        for t in range(nes):
            ordem = sorted(c.classes, key=lambda x: med[op][x][t])
            for k, cl in enumerate(ordem):
                rk[cl][t] = k + 1
        TB.append(tabela_derivada(c, f"E-7.2e-{op}", f"Posto de velocidade no {op} (1 = mais rápida)", rk, 0,
                                  origem="Ordem das médias de E-7.2a/b em cada estágio.", atende=["Sorted é a mais lenta até 32.999 faces", "Numba é a mais rápida; IntKey/FloatKey são as mais rápidas entre as de Python"], secao="7.2"))
    if "sorted" in c.classes:
        lin = []
        for cl in c.classes:
            if cl == "sorted":
                continue
            row = [NOME[cl]]
            for op in OPS:
                ts = [t for t in range(nes) if med[op][cl][t] > med[op]["sorted"][t]]
                row.append(milhar(N[ts[0]]) if ts else "nunca")
            lin.append(row)
        TB.append(Tabela("E-7.2e2", "Primeiro tamanho em que cada classe é mais lenta que a Sorted", ["Classe", "split", "simplify"], lin,
                         origem="Comparação das médias de E-7.2a/b com a Sorted em cada estágio.", atende=["as de chave complexa ultrapassam a Sorted a partir de ≈116 mil (218 mil no simplify de Dotted e Slots)"], secao="7.2"))
    # frio e quente
    for op in OPS:
        for reg in ("frio", "quente"):
            TB.append(tabela_nxc(c, f"E-7.2f-{op}-{reg}", f"Tempo do {op}, regime {reg} (µs)", _ext_regime(c, op, reg), 2,
                                 origem=f"E2: `lotes[].alvo.ns_{op}_{reg}`, média dos lotes, em µs.", atende=["base da leitura por regime (Seção 7.3.2)"], secao="7.2"))
    # acessos por chamada (maximo) e dicionario
    for op in OPS:
        TB.append(tabela_nxc(c, f"E-7.2g-{op}", f"Máximo de acessos ao dicionário por chamada de {op}",
                             _ext_estr(c, lambda s, op=op: ((s.get("estrutural") or {}).get(op) or {}).get("max")), 0, media_e_dp=False,
                             origem="E2 estrutural (uma execução por classe): `estrutural.<op>.max`.", atende=["máximo por chamada de 16 a 27 (split) e 28 a 42 (simplify)"], secao="7.2"))
    dic = [x for x in ("dotted", "slots", "byte", "intkey", "floatkey") if x in c.classes]
    def dest_dobra(est, classes, mat):
        d = set()
        for j, cl in enumerate(classes):
            for i, t in enumerate(est):
                if i > 0 and mat[cl].get(t) and mat[cl].get(est[i - 1]) and mat[cl][t][0] > mat[cl][est[i - 1]][0]:
                    d.add((i, j + 2))
        return d
    def _tp(campo):
        return c.exec_por_estagio(lambda s, e: s.get(campo))
    TB.append(tabela_nxc(c, "E-7.2h1", "Posições da tabela do dicionário nas execuções de tempo (negrito: a tabela dobrou neste estágio)",
                         _tp("slots"), 0, classes=dic, fmt=_fmt_slots, destaque=dest_dobra,
                         origem="E2 (execuções de tempo): `estagios[].slots`. Não é o arquivo estrutural: a história de inserções e remoções difere e a tabela dobra em outro estágio.",
                         atende=["a tabela dobra em ≈792 mil e dobrou antes (entre ≈218 mil e ≈349 mil)"], secao="7.2",
                         notas=["`*`: as execuções não concordam no estágio (a tabela dobrou em momentos diferentes entre execuções)."]))
    TB.append(tabela_nxc(c, "E-7.2h2", "Fator de carga da tabela do dicionário (ocupação / posições) nas execuções de tempo",
                         _tp("carga"), 2, classes=dic,
                         origem="E2 (execuções de tempo): `estagios[].carga`, média (dp) entre as 8 execuções.",
                         atende=["fator de carga 0,42 → 0,33 (≈218 mil → ≈349 mil) e 0,61 → 0,38 (≈639 mil → ≈792 mil)"], secao="7.2"))
    if c.subida_e1.get("numba"):
        # memoria vem do E1 (execucao de memoria), nao do E2 (execucoes de tempo)
        lin = [[str(e["estagio"] + 1), milhar(e["N"]), milhar(e["slots"]), pt(8 * e["slots"] / e["N"], 1), pt(e["carga"], 2)] for e in c.subida_e1["numba"]]
        TB.append(Tabela("E-4e", "Numba: tabela de endereçamento aberto (posições de 8 B)", ["Estágio", "N", "Posições", "Bytes da tabela por face", "Fator de carga"], lin,
                         origem="E1 memória da Numba (`e1_numba_*_memoria.json`, 1 execução): `subida[].slots` e `carga`; bytes por face = 8 × posições / N.",
                         atende=["tabela de 12 a 24 B/face e carga entre 1/3 e 2/3 (vale a partir de 545 faces)"], secao="4"))
    # --- memoria (7.4)
    TB += _memoria(c)
    # --- razoes (7.5) e acessos (7.6)
    TB += _razoes(c, med)
    return TB


def _fim_de_estagio(ck, fase):
    d = {}
    for k in ck:
        if k["fase"] == fase:
            d[k["estagio"]] = k
    return d


def _memoria(c):
    TB = []
    # uma execucao de memoria por classe; ultimo checkpoint de cada estagio
    for fase, ident in (("subida", "b1"), ("descida", "b2")):
        mat = {}
        for cl in c.classes:
            if not c.memoria[cl]:
                continue
            mat[cl] = {t: [k["bytes_malha"] / 1e6 for k in [v]] for t, v in _fim_de_estagio(c.memoria[cl][0], fase).items()}
        if mat:
            tb = tabela_nxc(c, f"E-7.4{ident}", f"Memória da malha (MB) no fim de cada estágio, {fase} do ciclo", mat, 2, media_e_dp=False,
                            origem="E1 memória (`e1_*_memoria.json`, 1 execução por classe): `bytes_malha` do último checkpoint de cada estágio.",
                            atende=["7,62 MB (Sorted) a 225,52 MB (Dotted) em ≈792 mil", "ao fim da descida: 41,94 MB (dicionário), Numba 16,78, Sorted 0,03"], secao="7.4")
            TB.append(tb)
    # bytes por face
    mat = {cl: {t: [k["bytes_malha"] / k["N"]] for t, k in _fim_de_estagio(c.memoria[cl][0], "subida").items()} for cl in c.classes if c.memoria[cl]}
    TB.append(tabela_nxc(c, "E-4d", "Bytes por face (subida): memória total da malha / N", mat, 1, media_e_dp=False,
                         origem="E1 memória: `bytes_malha` / `N`. A tabela do artigo (275, 123, 75, 75, 67, 17, 10 B/face) é a linha do estágio de ≈491 mil faces.",
                         atende=["Tabela 1: total por face", "Sorted ≈10 B/face; Numba 21 B/face em ≈792 mil"], secao="4"))
    # componentes
    lin = []
    for cl in c.classes:
        if not c.memoria[cl]:
            continue
        ck = c.memoria[cl][0]
        sub = [k for k in ck if k["fase"] == "subida"]
        pico = max(sub, key=lambda k: k["N"])
        fim = [k for k in ck if k["fase"] == "descida"][-1]
        tab = pico.get("getsizeof_F")
        lin.append([NOME[cl], milhar(pico["N"]), pt(pico["bytes_malha"] / 1e6, 2), pt(tab / 1e6, 2) if tab else "—",
                    pt((pico["bytes_malha"] - tab) / 1e6, 2) if tab else "—", pt(pico["bytes_malha"] / pico["N"], 1),
                    pt(fim["bytes_malha"] / 1e6, 2), pt(fim["getsizeof_F"] / 1e6, 2) if fim.get("getsizeof_F") else "—",
                    "sim" if tab and fim.get("getsizeof_F") == tab else "não" if tab else "—"])
    TB.append(Tabela("E-7.4c", "Memória no pico e ao fim da descida, com a parte do contêiner (tabela do dicionário ou vetor)",
                     ["Classe", "N no pico", "Total no pico (MB)", "Contêiner no pico (MB)", "Objetos no pico (MB)", "B/face no pico", "Total ao fim (MB)", "Contêiner ao fim (MB)", "Contêiner igual ao do pico?"], lin,
                     origem="E1 memória: `bytes_malha`, `getsizeof_F` (contêiner: tamanho do dict ou do vetor; não inclui chaves e valores) e `N`.",
                     atende=["tabela e objetos separados", "memória final depende do pico em seis das sete", "FloatKey ocupa 6,3 MB (≈9%) a menos que IntKey"], secao="7.4"))
    # reversibilidade
    lin = []
    for cl in c.classes:
        m = c.rev.get(cl) or []
        lin.append([NOME[cl], str(len(m)), str(sum(1 for x in m if x.get("ok_final"))), str(sum(x.get("recusados") or 0 for x in m))])
    lin.append(["Total", str(sum(int(r[1]) for r in lin)), str(sum(int(r[2]) for r in lin)), str(sum(int(r[3]) for r in lin))])
    TB.append(Tabela("E-7.4a", "Reversibilidade do ciclo (E1)", ["Classe", "Execuções (tempo + memória)", "Malha final = inicial", "Simplify recusados"], lin,
                     origem="`meta.ok_final` e `meta.recusados` dos arquivos `e1_*_x*.json` (sem `logdobrado`).", atende=["35 execuções, malha final igual à inicial, nenhum simplify recusado"], secao="7.4"))
    return TB


def _razoes(c, med):
    TB = []
    e3 = e3_por_estagio(c)
    e1 = e1_tempo(c)
    fr = {cl: _medias_regime(c, "simplify", "frio") for cl in [None]}[None]
    pad = med["simplify"]
    def mat(f):
        return {cl: {t: f(cl, t) for t in e3[cl]} for cl in e3}
    TB.append(tabela_derivada(c, "E-7.5a", "Razão simplify/split (E3, regime normal)", mat(lambda cl, t: e3[cl][t]["razao"]), 2,
                              origem="E3: `lotes[].normal.ns_simplify` / `ns_split`, média dos lotes, média entre as 4 execuções.",
                              atende=["razão entre 1,02 e 1,91", "no nível de ≈639 mil: 1,04; 1,02; 1,22; 1,14; 1,25"], secao="7.5"))
    desc = {cl: {t: (e1[cl][t][1] / (fr[cl][t])) for t in e1[cl] if cl in fr and t in fr[cl] and fr[cl][t] and e1[cl][t][1]} for cl in e1}
    TB.append(tabela_derivada(c, "E-7.5b", "Razão descida/frio: simplify da descida (E1) sobre o simplify a frio (E2)", desc, 2,
                              origem="E1: `descida[].lotes_ns` (ns/op) ÷ E2: `lotes[].alvo.ns_simplify_frio`; médias entre execuções.",
                              atende=["1,00–1,06 em ≈792 mil; 0,99–1,30 em 43 (Numba 2,14); 0,55–0,62 em ≈639 mil (complexa)"], secao="7.5"))
    abl = mat(lambda cl, t: e3[cl][t]["abl"])
    tb = tabela_derivada(c, "E-7.5c", "Razão sem/com a regra de rede Λ (simplify, E3)", abl, 2,
                         origem="E3: `lotes[].abl.ns_simplify` ÷ `lotes[].normal.ns_simplify`.", atende=["0,88 a 1,03", "média dos 12 estágios de 0,937 a 0,988; custo de 1,2% a 6,3%"], secao="7.5")
    mm = ["média dos estágios"]; cu = ["custo médio (% do tempo do simplify com a regra)"]
    for cl in tb.colunas[2:]:
        k = [x for x in abl if NOME[x] == cl][0]
        v = [x for x in abl[k].values() if x is not None]
        mm.append(pt(media(v), 3)); cu.append(pt(100 * (1 - media(v)), 1))
    tb.linhas += [["", *mm], ["", *cu]]
    TB.append(tb)
    e3f = mat(lambda cl, t: e3[cl][t]["fria"])
    e2f = {cl: {t: fr[cl][t] / pad[cl][t] for t in fr[cl]} for cl in fr}
    TB.append(tabela_derivada(c, "E-7.5d1", "Razão frio/normal do simplify medida no E3", e3f, 2, origem="E3: `lotes[].fria.ns_simplify` ÷ `normal.ns_simplify`.",
                              atende=["validação cruzada E3 × E2"], secao="7.5"))
    TB.append(tabela_derivada(c, "E-7.5d2", "Razão frio/padrão do simplify medida no E2", e2f, 2, origem="E2: `ns_simplify_frio` ÷ tempo padrão.",
                              atende=["a razão frio/normal difere em no máximo 0,09 entre E3 e E2 com 43 e ≈792 mil faces"], secao="7.5"))
    dif = {cl: {t: abs(e3f[cl][t] - e2f[cl][t]) for t in e3f[cl] if cl in e2f and t in e2f[cl] and e3f[cl][t] and e2f[cl][t]} for cl in e3f}
    TB.append(tabela_derivada(c, "E-7.5d3", "Diferença absoluta entre as duas razões frio/normal", dif, 3, origem="|E-7.5d1 − E-7.5d2|.",
                              atende=["diferença ≤ 0,09 com 43 e ≈792 mil faces"], secao="7.5"))
    # 7.6a acessos
    for op in OPS:
        TB.append(tabela_derivada(c, f"E-7.6a-{op}", f"Acessos médios ao dicionário por chamada de {op} (E3)", mat(lambda cl, t, op=op: e3[cl][t]["ac_" + op]), 1,
                                  origem="E3: `estrutural.<op>.media`.", atende=["15,0–19,3 por split; 25,8–38,2 por simplify; Dotted/Slots 25,8–28,0 contra 36,0–38,2"], secao="7.6"))
    ac = {cl: {t: e3[cl][t]["ac_simplify"] / e3[cl][t]["ac_split"] for t in e3[cl]} for cl in e3}
    TB.append(tabela_derivada(c, "E-7.6a-razao", "Razão de acessos simplify/split (E3)", ac, 2, origem="E-7.6a simplify ÷ split.", atende=["razão de acessos 1,34–1,86 contra 2,10–2,25 (Numba)"], secao="7.6"))
    # 7.6b razoes entre classes
    pares = (("byte", "intkey"), ("floatkey", "intkey"), ("intkey", "numba"), ("sorted", "intkey"))
    for op in OPS:
        d = {}
        for a, b in pares:
            if a in med[op] and b in med[op]:
                d[f"{NOME[a]}/{NOME[b]}"] = {t: med[op][a][t] / med[op][b][t] for t in med[op][a]}
        N = c.N()
        cols = list(d)
        lin = [[str(t + 1), milhar(N[t])] + [pt(d[k][t], 2) for k in cols] for t in sorted(next(iter(d.values())))]
        lin.append(["", "média"] + [pt(media(list(d[k].values())), 2) for k in cols])
        TB.append(Tabela(f"E-7.6b-{op}", f"Razões de tempo entre classes no {op}", ["Estágio", "N"] + cols, lin,
                         origem="Razões das médias de E-7.2a/b.", atende=["Numba 3,3–5,1× (split) e 4,8–6,2× (simplify) mais rápida que IntKey", "FloatKey mais lenta que IntKey em média 5% e 6%", "Sorted ×1,4"], secao="7.6"))
    return TB