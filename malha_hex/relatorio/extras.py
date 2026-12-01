"""Tabelas pequenas do curto (A2, A5, A10, A13) e de 6.3 (parametros, maquina)."""
from . import agrega
from .nucleo import NOME, OPS, Tabela, media, milhar, pt
from ..analise import teste_tolerancia as T


def tabelas(c):
    TB = []
    cfg = c.config
    ne = {k: max((len(v) for v in d.values()), default=0) for k, d in (("E2", c.e2), ("E3", c.e3), ("E1", c.e1))}
    n_aa = max((sum(1 for e in c.aa if e["classe"] == cl) for cl in c.classes), default=0)
    lin = [["Estágios (tamanhos distintos)", str(c.n_estagios), "campo `n_estagios`"], ["Profundidade máxima R", str(cfg.get("R")), "campo `R`"],
           ["Limite de splits por estágio", milhar(cfg.get("max_ops")), "campo `max_ops`"], ["Passadas de balanceamento", str(cfg.get("passadas_balanco")), "campo `passadas_balanco`"],
           ["Sondas por lote (k)", str(cfg.get("k")), "campo `k`"], ["Rodadas por malha (m) + aquecimento", f"{cfg.get('m')} + {cfg.get('aquecimento')}", "campos `m`, `aquecimento`"],
           ["Nível do controle", str(cfg.get("nivel_controle")), "campo `nivel_controle`"], ["Buffer de expulsão da cache (MB)", str(cfg.get("buffer_cache_mb")), "campo `buffer_cache_mb`"],
           ["Execuções do E2 (por classe)", str(ne["E2"]), "contagem de arquivos de tempo"], ["Execuções do E3 (por classe)", str(ne["E3"]), "contagem de arquivos"],
           ["Execuções do E1 de tempo (por classe)", str(ne["E1"]), "contagem de arquivos"], ["Execuções do A/A (por classe)", str(n_aa), "contagem de arquivos"],
           ["Semente da campanha", str(cfg.get("semente")), "campo `semente`"], ["Coleta de lixo", str(cfg.get("gc_modo")), "campo `gc_modo`"]]
    TB.append(Tabela("A2", "Parâmetros efetivos dos experimentos", ["Parâmetro", "Valor", "Origem"], lin,
                     "`meta.config` do primeiro arquivo do E2 e contagem dos arquivos da campanha.", ["k=100, m=5+1, execuções 8/4/4, controle no nível 4, 30 A/A, buffer 128 MB"], secao="6.3"))
    amb = c.ambiente
    lin = [[k, str(amb.get(k, "—"))] for k in ("python", "implementacao", "so", "processador", "cpus", "numpy", "numba", "llvmlite")]
    TB.append(Tabela("E-6.3b", "Máquina e bibliotecas registradas pela campanha", ["Campo", "Valor"], lin, "`ambiente` do primeiro arquivo do E2. O tamanho da cache L3 não é gravado (ver apêndice).",
                     ["CPython 3.13, 64 bits; Numba 0.68.1; llvmlite 0.50.0; numpy 2.4.3"], secao="6.3"))
    # A5
    med = {op: agrega._medias(agrega._ext_tempo(c, op)) for op in OPS}
    N = c.N()
    lin = []
    for cl in c.classes:
        row = [NOME[cl]]
        for op in OPS:
            d = med[op][cl]
            row += [pt(d[0], 2), pt(d[len(N) - 1], 2), pt(d[len(N) - 1] / d[0], 1)]
        lin.append(row)
    TB.append(Tabela("A5", f"Tempo médio (µs) com {milhar(N[0])} faces e com {milhar(N[-1])} faces, e razão", ["Classe", "split: menor N", "split: maior N", "split: razão", "simplify: menor N", "simplify: maior N", "simplify: razão"], lin,
                     "E2, tempo padrão: primeiro e último estágio de E-7.2a/b.", ["11,4 a 16,6 vezes; Numba 1,0 µs e Dotted 75,9 µs em ≈792 mil"], secao="7.2"))
    # A10
    lin = []
    for cl in c.classes:
        if not c.memoria.get(cl):
            continue
        ck = c.memoria[cl][0]
        pico = max([k for k in ck if k["fase"] == "subida"], key=lambda k: k["N"])
        fim = [k for k in ck if k["fase"] == "descida"][-1]
        lin.append([NOME[cl], milhar(pico["N"]), pt(pico["bytes_malha"] / 1e6, 2), milhar(fim["N"]), pt(fim["bytes_malha"] / 1e6, 2)])
    TB.append(Tabela("A10", "Memória da malha no maior tamanho e ao fim da descida (MB)", ["Classe", "N no maior tamanho", "MB no maior tamanho", "N ao fim da descida", "MB ao fim da descida"], lin,
                     "E1 memória: `bytes_malha` do último checkpoint da subida e da descida.", ["7,62 a 225,52 MB em ≈792 mil; 41,94 MB (dicionário), Numba 16,78, Sorted 0,03 ao fim"], secao="7.4"))
    # A13
    e3 = agrega.e3_por_estagio(c); e1 = agrega.e1_tempo(c)
    fr = agrega._medias_regime(c, "simplify", "frio")
    last = len(N) - 1
    lin = []
    for cl in c.classes:
        if cl not in e3:
            continue
        d = e1.get(cl, {})
        desc = lambda t: (d[t][1] / fr[cl][t]) if t in d and d[t][1] and fr.get(cl, {}).get(t) else None
        f = lambda v: pt(v, 2) if v is not None else "—"
        lin.append([NOME[cl], f(e3[cl][0]["razao"]), f(e3[cl][last]["razao"]), f(desc(0)), f(desc(last)), f(e3[cl][0]["abl"]), f(e3[cl][last]["abl"])])
    TB.append(Tabela("A13", "Razões com o menor e o maior tamanho", ["Classe", "simplify/split: menor N", "simplify/split: maior N", "descida/frio: menor N", "descida/frio: maior N", "sem/com Λ: menor N", "sem/com Λ: maior N"], lin,
                     "E3 (simplify/split e sem/com Λ) e E1 sobre E2 (descida/frio) no primeiro e no último estágio de E-7.5a–c.", ["1,05 (Numba) a 1,85 (Byte) com 43 faces; 1,03 a 1,70 com ≈792 mil"], secao="7.5"))
    return TB