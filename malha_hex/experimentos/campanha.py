"""
campanha.py -- orquestrador SERIAL dos experimentos (nunca roda dois trabalhos ao mesmo tempo).

Subcomandos
  piloto   --preset niveis|geometrico|parcial [opcoes]   3 execucoes de E2 (tempo) por classe + 1 estrutural; no fim
                                                 mostra o comando `python -m malha_hex.analise.teste_tolerancia dimensiona`.
  campanha --preset ... --R_exec 16 [opcoes]     E2 (R_exec execucoes por classe, tempo) + E2 estrutural (1 por
                                                 classe) + E2 ordem aleatoria (--n_alea execucoes, um processo por
                                                 estagio) + E3 (--n_exec3) + E1 (--n_exec1 tempo; log dobrado so se --n_exec1_dobrado>0;
                                                 1 memoria, com tracemalloc so em --classes_tracemalloc). Use --so e2,e3,e1 para escolher.
  status   --saida DIR                           lista trabalhos feitos / faltantes (le plano/plano.json)
Cada trabalho = `python exp_*.py --config <json>` em PROCESSO NOVO. Ordem embaralhada entre classes com a semente
--semente_ordem (registrada em plano/plano.json). Retoma: pula trabalhos cujo JSON de saida ja existe.
Opcoes de crescimento/medida (--m, --k, --R, --max_ops, --alvos_N, --limite_ram_gb, --saida, --tag, ...) sao as
mesmas de configuracao e valem para todos os trabalhos. --pausa S: segundos entre trabalhos.
"""
import argparse
import json
import os
import random
import subprocess
import sys
import time
from dataclasses import fields

from malha_hex.experimentos.comum import configuracao as C

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raiz do repositorio (cwd dos trabalhos)
PASTAS = dict(e2="tempo", e3="split_simplify", e1="ciclo", aa="controle_aa", e4="chaves", chamada="chaves")
CLASSES = ("dotted", "slots", "byte", "intkey", "floatkey", "sorted", "numba")
SCRIPT = dict(e2="e2_tempo_vs_tamanho", e3="e3_split_vs_simplify", e1="e1_ciclo", aa="aa_controle", e4="e4_chaves", chamada="chamada_njit")  # modulos em malha_hex.experimentos


def nome_saida(exp, d):
    """Nome do arquivo de saida de um trabalho (espelha o que cada exp_*.py grava)."""
    tag = d.get("tag") or "x"
    if exp == "e2":
        suf = f"_e{d['estagio_unico']}" if d["ordem"] == "aleatoria" else ""
        return PASTAS[exp] + "/" + f"e2_{d['classe']}_{tag}_x{d['exec_id']}_{d['modo']}{suf}.json"
    if exp == "e4":
        return PASTAS[exp] + "/" + f"e4_chaves_{tag}.json"
    if exp == "chamada":
        return PASTAS[exp] + "/" + f"chamada_njit_{tag}.json"
    if exp == "aa":
        return PASTAS[exp] + "/" + f"aa_{d['classe']}_{tag}_x{d['exec_id']}_{d['aa_modo']}.json"
    if exp == "e3":
        return PASTAS[exp] + "/" + f"e3_{d['classe']}_{tag}_x{d['exec_id']}.json"
    return PASTAS[exp] + "/" + f"e1_{d['classe']}_{tag}_x{d['exec_id']}_{d['modo']}{'_logdobrado' if d.get('log_dobrado') else ''}.json"


def monta_plano(base, so, R_exec, n_alea, n_exec3, n_exec1, semente_ordem, piloto=False, classes=None, n_exec_aa=30, aa_modos=("isolado",), n_exec1_dobrado=0, classes_tracemalloc=("byte", "intkey")):
    jobs = []
    d0 = C.para_dict(base)

    def add(exp, classe, **kw):
        d = dict(d0); d.update(classe=classe, **kw)
        jobs.append(dict(exp=exp, cfg=d, arquivo=nome_saida(exp, d)))
    for cl in (classes or CLASSES):
        if "e2" in so:
            for x in range(R_exec):
                add("e2", cl, exec_id=x, modo="tempo", ordem="subida")
            add("e2", cl, exec_id=0, modo="estrutural", ordem="subida")
            if n_alea:
                for x in range(n_alea):
                    for est in range(base.estagios_total):
                        add("e2", cl, exec_id=1000 + x, modo="tempo", ordem="aleatoria", estagio_unico=est)
        if "aa" in so:
            for md in aa_modos:
                for x in range(n_exec_aa):
                    add("aa", cl, exec_id=x, modo="tempo", aa_modo=md, ordem="subida")
        if "e3" in so and not piloto:
            for x in range(n_exec3):
                add("e3", cl, exec_id=x, variante_cache_fria=True, ablacao_lattice=True)
        if "e1" in so and not piloto:
            # E1 usa o MESMO crescimento do E2 (preset da campanha); o log registra tambem os splits forcados do balanceamento
            ov = dict(regime="U")
            for x in range(n_exec1):
                add("e1", cl, exec_id=x, modo="tempo", **ov)
            for x in range(n_exec1_dobrado):
                add("e1", cl, exec_id=x, modo="tempo", log_dobrado=True, **ov)
            add("e1", cl, exec_id=0, modo="memoria", ckpt_ops=5000, rastreia_memoria=(cl in classes_tracemalloc), **ov)
    if "e4" in so and not piloto:        # E4 (hash/sondagem das chaves reais): UM trabalho; independe da classe (cresce uma Byte)
        add("e4", "byte", exec_id=0)
    if "chamada" in so and not piloto and "numba" in (classes or CLASSES):     # criterio (fronteira Python->njit) na maquina de medicao
        add("chamada", "numba", exec_id=0)
    random.Random(semente_ordem).shuffle(jobs)
    return jobs


def roda_job(j, saida, tempo_max=None):
    pasta = os.path.join(saida, "plano", "configs")
    os.makedirs(pasta, exist_ok=True)
    cam = os.path.join(pasta, os.path.basename(j["arquivo"]).replace(".json", "_cfg.json"))
    d = dict(j["cfg"]); d["saida"] = saida
    json.dump(d, open(cam, "w"), indent=1)
    t = time.time()
    r = subprocess.run([sys.executable, "-m", "malha_hex.experimentos." + SCRIPT[j["exp"]], "--config", cam],
                       cwd=RAIZ, timeout=tempo_max)
    return r.returncode, time.time() - t


def executa(plano, saida, pausa=0.0, dry=False, tempo_max=None):
    feitos = faltam = 0
    t_inicio = time.time()
    tempos = []
    for n, j in enumerate(plano, 1):
        if os.path.exists(os.path.join(saida, j["arquivo"])):
            feitos += 1
            continue
        faltam += 1
        if dry:
            print("FALTA", j["arquivo"]); continue
        restante = [x for x in plano[n:] if not os.path.exists(os.path.join(saida, x["arquivo"]))]
        est = (sum(tempos) / len(tempos) * len(restante)) if tempos else None
        print(f"[{n}/{len(plano)}] {j['arquivo']}" + (f"  (restam ~{est/60:.0f} min)" if est else ""), flush=True)
        rc, dt = roda_job(j, saida, tempo_max)
        tempos.append(dt)
        with open(os.path.join(saida, "plano", "log.txt"), "a") as f:
            f.write(f"{time.strftime('%F %T')}\t{j['arquivo']}\trc={rc}\t{dt:.1f}s\n")
        if rc:
            print("  ERRO rc=", rc, "(veja o traceback acima; segue para o proximo)")
        if pausa:
            time.sleep(pausa)
    return dict(feitos=feitos, executados_agora=len(tempos), faltavam=faltam, t_s=time.time() - t_inicio)


def _le_config(caminho, validos):
    """Le um arquivo JSON de configuracao da campanha: {"opcao": valor, ...} com os mesmos nomes das opcoes de linha de
    comando (sem '--'). Chaves que comecam com '_' sao comentarios. Listas de nomes (classes, aa_modos, classes_tracemalloc, so) viram 'a,b,c'. Opcao desconhecida e erro."""
    with open(caminho, encoding="utf-8") as f:
        d = json.load(f)
    d = {k: v for k, v in d.items() if not k.startswith("_")}
    ruins = sorted(set(d) - validos)
    if ruins:
        raise SystemExit(f"opcao(oes) desconhecida(s) em {caminho}: {', '.join(ruins)}")
    listas_csv = {"classes", "aa_modos", "classes_tracemalloc", "so"}      # listas de nomes viram 'a,b,c'; as demais (aa_N, alvos_N) seguem como JSON
    return {k: (",".join(map(str, v)) if (isinstance(v, list) and k in listas_csv) else v) for k, v in d.items()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    subs = []
    for nome in ("piloto", "campanha"):
        p = sub.add_parser(nome)
        subs.append(p)
        p.add_argument("--config", default=None, help="arquivo JSON com as opcoes da campanha (ex.: configs/artigo.json); opcoes dadas na linha de comando valem mais que o arquivo")
        p.add_argument("--preset", choices=["niveis", "geometrico", "parcial"], default="parcial")
        p.add_argument("--n_min", type=int, default=355); p.add_argument("--n_max", type=int, default=3_070_000)
        p.add_argument("--R_exec", type=int, default=3 if nome == "piloto" else 8)
        p.add_argument("--n_alea", type=int, default=0); p.add_argument("--n_exec3", type=int, default=4)
        p.add_argument("--n_exec1", type=int, default=4); p.add_argument("--n_exec1_dobrado", type=int, default=0, help="E1 com log dobrado (validacao do piloto; 0 na campanha)"); p.add_argument("--classes_tracemalloc", default="byte,intkey", help="classes cuja memoria do E1 e medida com tracemalloc"); p.add_argument("--so", default="e2,e3,e1,aa", help="experimentos: e2,e3,e1,aa,e4,chamada (aa = A/A do controle; e4 = hash/sondagem das chaves, NAO faz parte do padrao: usa-se o E4 antigo do artigo; chamada = fronteira Python->njit da numba)")
        p.add_argument("--n_exec_aa", type=int, default=30); p.add_argument("--aa_modos", default="isolado", help="isolado (padrao) e/ou ao_lado (lento; so se o O(1) for confirmado)")
        p.add_argument("--classes", default=",".join(CLASSES), help="classes a executar (ex.: intkey,byte)")
        p.add_argument("--semente_ordem", type=int, default=2024); p.add_argument("--pausa", type=float, default=0.0)
        p.add_argument("--dry", action="store_true", help="so lista o que falta")
        for f in fields(C.Config):
            p.add_argument("--" + f.name, default=None)
    p = sub.add_parser("status"); p.add_argument("--saida", required=True)
    pre = argparse.ArgumentParser(add_help=False)
    pre.add_argument("--config")
    pc, _ = pre.parse_known_args(argv)
    if pc.config:
        validos = {act.dest for act in subs[0]._actions} - {"help", "config"}
        cfg_arq = _le_config(pc.config, validos)
        for p in subs:
            p.set_defaults(**cfg_arq)
    a, resto = ap.parse_known_args(argv)
    if a.cmd == "status":
        plano = json.load(open(os.path.join(a.saida, "plano", "plano.json")))["jobs"]
        falta = [j["arquivo"] for j in plano if not os.path.exists(os.path.join(a.saida, j["arquivo"]))]
        print(f"{len(plano) - len(falta)}/{len(plano)} feitos; faltam {len(falta)}")
        for x in falta[:20]:
            print("  falta", x)
        return dict(total=len(plano), faltam=len(falta))
    cli = [f"--{k}" for k in ()]  # (campos passam por da_linha_de_comando abaixo)
    args_cfg = ["--preset", a.preset, "--n_min", str(a.n_min), "--n_max", str(a.n_max)]
    for f in fields(C.Config):
        v = getattr(a, f.name)
        if v is not None:
            args_cfg += ["--" + f.name, v if isinstance(v, str) else json.dumps(v)]
    base = C.da_linha_de_comando(args_cfg)
    base.valida()
    so = set(a.so.split(","))
    plano = monta_plano(base, so, a.R_exec, a.n_alea, a.n_exec3, a.n_exec1, a.semente_ordem, a.cmd == "piloto",
                         classes=tuple(c for c in a.classes.split(",") if c),
                         n_exec_aa=a.n_exec_aa, aa_modos=tuple(m for m in a.aa_modos.split(",") if m),
                         n_exec1_dobrado=a.n_exec1_dobrado, classes_tracemalloc=tuple(c for c in a.classes_tracemalloc.split(",") if c))
    base.saida = os.path.abspath(base.saida)
    os.makedirs(os.path.join(base.saida, "plano"), exist_ok=True)
    json.dump(dict(semente_ordem=a.semente_ordem, base=C.para_dict(base), jobs=plano),
              open(os.path.join(base.saida, "plano", "plano.json"), "w"), indent=1)
    print(f"{len(plano)} trabalhos; saida em {base.saida}")
    r = executa(plano, base.saida, a.pausa, a.dry)
    print(r)
    if a.cmd == "piloto" and not a.dry:
        print(f"\nProximo passo:  python -m malha_hex.analise.teste_tolerancia dimensiona --dados {base.saida} --eps 0.20")
    return r


if __name__ == "__main__":
    main()