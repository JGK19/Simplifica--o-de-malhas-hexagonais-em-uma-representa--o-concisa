"""
executar.py -- roda os experimentos de corretude e grava um JSON por experimento em --saida
(padrao: resultados/campanha/corretude).
Uso:  python -m malha_hex.corretude.executar [--rapido] [--so A,B,... | --so fuzz_comum,...] [--jobs N] [--saida DIR]

Experimentos:
  A  fuzz_comum         fuzz comum (3 classes, N=2 e N=4, R=8): matriz de confusao, causas, verificador_geometrico a cada 200 operacoes
  B  refino_parcial     fuzz com refino parcial + balanceamento (R=6,7; frac 0.2/0.4; 3 ordens de desfazer)
  C  foco_profundidade  foco em profundidade R=13, 14 (Sussner: ate 14 subdivisoes) e 16 (maior), kappa 1.2 e 2.5, foco no centro e na borda
  D  refino_uniforme    refino uniforme por passada global (R=5,6) e desfazer
  E  identidade         propriedades: identidade por operacao e fotos por nivel
  F  completude         completude (ponto fixo volta a base?) real x mutante on_lattice=True, por familia, Wilson 95%
  G  exaustivo          auditoria exaustiva N=1: R=2 (esgota) e R=3 (limitado a max_estados)
  H  mutantes           deteccao dos mutantes (tabela)
Cada tarefa e uma chamada de funcao independente rodada num processo (concurrent.futures).
"""
import argparse
import concurrent.futures as cf
import json
import os
import time

from malha_hex.corretude import completude
from malha_hex.corretude import exaustivo
from malha_hex.corretude import fuzz
from malha_hex import leitura
from malha_hex.corretude import mutantes
from malha_hex.corretude import propriedades
from malha_hex.corretude import sessao

SAIDA = os.path.join("resultados", "campanha", "corretude")   # padrao; muda com --saida
NOME = dict(A="fuzz_comum", B="refino_parcial", C="foco_profundidade", D="refino_uniforme",
            E="identidade", F="completude", G="exaustivo", H="mutantes")   # letra interna -> nome do arquivo
ORDENS = ("aleatoria", "escala_decrescente", "insercao")


# ------------------------------------------------------------------ tarefas (funcoes de topo, picklaveis) -----
def t_comum(nome, N, R, n_ops, seed):
    return fuzz.fuzz_comum(nome, N, R, n_ops, seed, cada=200)


def t_bal(nome, N, R, passadas, frac, seed, ordem):
    return fuzz.fuzz_balanceado(nome, N, R, passadas, frac, seed, ordem)


def t_foco(nome, N, R, seed, kappa, ordem, modo="centro"):
    return fuzz.fuzz_foco(nome, N, R, seed, kappa, ordem, foco_modo=modo)


def t_unif(nome, N, R, passadas, seed, ordem):
    return fuzz.fuzz_uniforme(nome, N, R, passadas, seed, ordem)


def t_ident(nome, N, R, seed, n_testes, bal):
    return propriedades.prop_identidade(nome, N, R, seed, n_testes, bal)


def t_niveis(nome, N, R, passadas, ordem, seed):
    return propriedades.prop_niveis(nome, N, R, passadas, ordem, seed)


def t_compl(familia, nome, seed, mut, kw):
    cl = mutantes.registro(mut) if mut else None
    linhas, res = completude.experimento(familia, nome, [seed], classes=cl, **kw)
    return {"linhas": linhas, "resumo": res, "familia": familia, "mutante": mut}


def t_exaust(nome, N, R, max_estados):
    t = time.time()
    r = exaustivo.audita(nome, N, R, max_estados)
    r["tempo_s"] = round(time.time() - t, 1)
    return r


def t_mutante(mut, nome):
    cl = mutantes.registro(mut)
    a = fuzz.fuzz_balanceado(nome, 2, 6, 6, 0.3, 2, classes=cl)
    b = fuzz.fuzz_comum(nome, 2, 7, 3000, 3, cada=100, classes=cl)
    p = propriedades.prop_identidade(nome, 2, 6, 5, 150, False, classes=cl)
    res = sessao.soma_resumos([a, b])
    m = res["matriz"]
    c = p["cont"]
    return {"mutante": mut, "classe": nome,
            "falha_seguranca_GC": sum(v for k, v in m.items() if k.startswith("GC/") and k.endswith("deveria=0/aceitou=1")),
            "falha_seguranca_G": sum(v for k, v in m.items() if k.startswith("G/") and k.endswith("deveria=0/aceitou=1")),
            "incompletude_GC": sum(v for k, v in m.items() if k.startswith("GC/") and k.endswith("deveria=1/aceitou=0")),
            "resultado_diferente": res["contagens"].get("resultado_diferente", 0),
            "violacoes_checker": res["contagens"].get("violacoes_checker", 0),
            "retorna_base_balanceado": a["params"]["retorna_base"],
            "identidade_ordem_falhou": sum(v for k, v in c.items() if k.endswith("/testes")) - sum(v for k, v in c.items() if k.endswith("/ordem")),
            "identidade_estado_falhou": sum(v for k, v in c.items() if k.endswith("/testes")) - sum(v for k, v in c.items() if k.endswith("/identidade"))}


# ------------------------------------------------------------------ montagem -----------------------------------
def monta(rapido):
    S = (lambda a, b: range(a if not rapido else a, (b if not rapido else a + max(2, (b - a) // 4))))
    jobs = {}
    jobs["A"] = [(t_comum, (nome, N, 8, 4000 if rapido else 15000, s)) for nome in leitura.NOMES for N in (2, 4) for s in S(0, 8)]
    jobs["B"] = [(t_bal, (nome, 2, R, 6, fr, s, o)) for nome in (("byte",) if True else leitura.NOMES) for R in (6, 7)
                 for fr in (0.2, 0.4) for s in S(0, 20) for o in ORDENS]
    jobs["B"] += [(t_bal, (nome, 2, 6, 6, 0.3, s, "aleatoria")) for nome in ("dotted", "slots") for s in S(0, 6)]
    jobs["C"] = [(t_foco, ("byte", 2, R, s, k, o, modo)) for R in (13, 14, 16) for k in (1.2, 2.5) for modo in ("centro", "borda")
                 for s in S(0, 10) for o in ORDENS]
    jobs["C"] += [(t_foco, (nome, 2, 14, s, 2.5, "aleatoria", modo)) for nome in ("dotted", "slots") for modo in ("centro", "borda") for s in S(0, 3)]
    jobs["D"] = [(t_unif, (nome, 2, R, R, s, o)) for nome in leitura.NOMES for R in (5, 6) for s in S(0, 3) for o in ORDENS]
    jobs["E"] = [(t_ident, (nome, 2, 7, s, 300 if not rapido else 100, bal)) for nome in leitura.NOMES for bal in (False, True) for s in S(0, 5)]
    jobs["E"] += [(t_niveis, (nome, 2, R, R, o, s)) for nome in leitura.NOMES for R in (5, 6) for o in ("inversa", "varredura_aleatoria") for s in S(0, 2)]
    fam = [("uniforme", dict(R=5)), ("parcial", dict(R=6, passadas=5, frac=0.3)), ("balanceado", dict(R=6, passadas=5, frac=0.3)),
           ("foco", dict(R=10, kappa=2.5)), ("foco_sem_balanco", dict(R=10, kappa=2.5))]
    jobs["F"] = [(t_compl, (f, "byte", s, m, kw)) for f, kw in fam for m in (None, "on_lattice_true") for s in S(0, 20)]
    jobs["G"] = [(t_exaust, ("byte", 1, 2, 100000)), (t_exaust, ("byte", 1, 3, 15000 if rapido else 60000)),
                 (t_exaust, ("dotted", 1, 2, 100000)), (t_exaust, ("slots", 1, 2, 100000))]
    jobs["H"] = [(t_mutante, (m, nome)) for m in mutantes.NOMES for nome in leitura.NOMES]
    return jobs


def _limpa(o):
    """torna o resultado serializavel em JSON: chaves nao-str viram str, complex vira str, tuplas viram listas"""
    if isinstance(o, dict):
        return {(k if isinstance(k, str) else str(k)): _limpa(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, set, frozenset)):
        return [_limpa(v) for v in o]
    if isinstance(o, complex):
        return str(o)
    return o


def _chama(args):
    f, a = args
    return f(*a)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rapido", action="store_true")
    ap.add_argument("--so", default="")
    ap.add_argument("--jobs", type=int, default=0)
    ap.add_argument("--saida", default=SAIDA)
    a = ap.parse_args()
    saida = a.saida
    os.makedirs(saida, exist_ok=True)
    jobs = monta(a.rapido)
    inv = {v: k for k, v in NOME.items()}
    escolha = [inv.get(x, x) for x in a.so.split(",") if x] or sorted(jobs)
    nproc = a.jobs or max(1, (os.cpu_count() or 2) - 0)
    for exp in escolha:
        t = time.time()
        with cf.ProcessPoolExecutor(nproc) as ex:
            res = list(ex.map(_chama, jobs[exp], chunksize=1))
        with open(os.path.join(saida, f"{NOME[exp]}.json"), "w") as fh:
            json.dump(_limpa(res), fh, default=str)
        print(f"{exp}: {len(res)} tarefas em {time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    main()
