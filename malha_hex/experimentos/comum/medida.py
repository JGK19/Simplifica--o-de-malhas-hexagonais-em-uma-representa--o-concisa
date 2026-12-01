"""
medida.py -- regras de medida de tempo.

Nao mede nada do projeto: fornece as ferramentas que impedem que ruido vire resultado.

Modelo de uma medida
    preparar()          -> estado     (NAO cronometrado; cria o estado inicial de UMA repeticao)
    executar(estado)    -> None       (cronometrado; faz exatamente k operacoes)
  Cada repeticao chama preparar() de novo (estado novo), ja que operacoes de malha mudam o estado.
  O resultado de uma repeticao e  ns_por_op = (t_fim - t_ini - custo_do_relogio) / k.

API
    ambiente(arquivos=())                 dict com versao do Python, SO, CPU, bibliotecas, carga, sha1 de arquivos
    calibra_relogio(n)                    custo (ns) de um par de leituras de perf_counter_ns
    bootstrap_ic(valores, estat, ...)     intervalo de confianca por bootstrap
    resumo(valores)                       n, mediana, q1, q3, min, max, ic95 da mediana
    mede(preparar, executar, k, n_rep, aquecimento, gc_modo)
    intercalado(configs, k, n_rep, aquecimento, gc_modo)    A,B,A,B,... com rotacao da ordem
    compara(a, b)                         razao pareada a/b com ic95 e "distinguivel"
    roda_em_processo("modulo:funcao", kwargs)   executa em interpretador NOVO; devolve o JSON retornado
    grava_json(caminho, obj)              grava obj + ambiente
"""
import gc
import hashlib
import json
import os
import platform
import random
import statistics
import subprocess
import sys
import time
from datetime import datetime

AQUI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))  # raiz do repositorio
_RELOGIO = {"par_ns": None}


# --------------------------------------------------------------------------- #
# ambiente                                                                     #
# --------------------------------------------------------------------------- #
def _versao(modulo):
    try:
        m = __import__(modulo)
        return getattr(m, "__version__", "?")
    except Exception:
        return None


def ambiente(arquivos=()):
    """Registro do ambiente da medida (vai dentro de todo JSON de resultado)."""
    sha = {}
    for a in arquivos:
        try:
            with open(a, "rb") as f:
                sha[os.path.basename(a)] = hashlib.sha1(f.read()).hexdigest()
        except OSError:
            sha[os.path.basename(a)] = None
    try:
        carga = os.getloadavg()
    except (AttributeError, OSError):
        carga = None
    return {
        "data": datetime.now().astimezone().isoformat(timespec="seconds"),
        "python": sys.version.replace("\n", " "),
        "implementacao": platform.python_implementation(),
        "so": platform.platform(),
        "maquina": platform.machine(),
        "processador": platform.processor(),
        "cpus": os.cpu_count(),
        "numpy": _versao("numpy"),
        "numba": _versao("numba"),
        "llvmlite": _versao("llvmlite"),
        "pympler": _versao("pympler"),
        "gc_limiares": list(gc.get_threshold()),
        "carga_media_1_5_15min": list(carga) if carga else None,
        "sha1_arquivos": sha,
    }


# --------------------------------------------------------------------------- #
# relogio                                                                      #
# --------------------------------------------------------------------------- #
def calibra_relogio(n=200000):
    """Custo medio (ns) de UM par de leituras de perf_counter_ns (t0 e t1). E subtraido de
    cada medida. Calibrado uma vez por processo (mediana de 7 rodadas)."""
    pc = time.perf_counter_ns
    rodadas = []
    for _ in range(7):
        t = pc()
        for _ in range(n):
            a = pc()
            b = pc()
        rodadas.append((pc() - t) / n)
    # cada iteracao tem 2 leituras + o laco; o par t0/t1 de uma medida custa ~ uma iteracao
    _RELOGIO["par_ns"] = statistics.median(rodadas)
    return _RELOGIO["par_ns"]


def _custo_relogio():
    if _RELOGIO["par_ns"] is None:
        calibra_relogio(50000)
    return _RELOGIO["par_ns"]


# --------------------------------------------------------------------------- #
# estatistica                                                                  #
# --------------------------------------------------------------------------- #
def _quantil(v, q):
    v = sorted(v)
    if len(v) == 1:
        return v[0]
    pos = q * (len(v) - 1)
    i = int(pos)
    f = pos - i
    return v[i] if i + 1 >= len(v) else v[i] * (1 - f) + v[i + 1] * f


def bootstrap_ic(valores, estat=statistics.median, n_boot=2000, seed=12345, nivel=0.95):
    """IC percentil por bootstrap simples (reamostragem com reposicao). Semente fixa:
    o mesmo dado da sempre o mesmo intervalo."""
    rnd = random.Random(seed)
    n = len(valores)
    est = sorted(estat([valores[rnd.randrange(n)] for _ in range(n)]) for _ in range(n_boot))
    a = (1 - nivel) / 2
    return [_quantil(est, a), _quantil(est, 1 - a)]


def resumo(valores, n_boot=2000, seed=12345):
    v = list(valores)
    return {
        "n": len(v),
        "mediana": statistics.median(v),
        "q1": _quantil(v, 0.25),
        "q3": _quantil(v, 0.75),
        "min": min(v),
        "max": max(v),
        "ic95_mediana": bootstrap_ic(v, statistics.median, n_boot, seed) if len(v) > 1 else None,
    }


# --------------------------------------------------------------------------- #
# medida                                                                       #
# --------------------------------------------------------------------------- #
def _uma(preparar, executar, k, gc_modo):
    """Uma repeticao: estado novo, coleta de lixo FORA do tempo, executa k operacoes cronometradas."""
    estado = preparar()
    gc.collect()
    pc = time.perf_counter_ns
    reabilita = gc.isenabled()
    if gc_modo == "off":
        gc.disable()
    try:
        t0 = pc()
        executar(estado)
        t1 = pc()
    finally:
        if gc_modo == "off" and reabilita:
            gc.enable()
    del estado
    return (t1 - t0 - _custo_relogio()) / k


def mede(preparar, executar, k, n_rep, aquecimento=2, gc_modo="on"):
    """n_rep repeticoes independentes (+ `aquecimento` descartadas). gc_modo: 'on' ou 'off'.
    Devolve dict(ns_por_op=[...], resumo=..., k=..., gc_modo=...)."""
    if gc_modo not in ("on", "off"):
        raise ValueError("gc_modo deve ser 'on' ou 'off'")
    for _ in range(aquecimento):
        _uma(preparar, executar, k, gc_modo)
    v = [_uma(preparar, executar, k, gc_modo) for _ in range(n_rep)]
    return {"ns_por_op": v, "resumo": resumo(v), "k": k, "gc_modo": gc_modo}


def intercalado(configs, k, n_rep, aquecimento=2, gc_modo="on"):
    """configs: dict ordenado nome -> (preparar, executar). Roda as configuracoes em rodadas
    A,B,C,A,B,C,... e ROTACIONA a ordem a cada rodada (r-esima rodada comeca na configuracao r mod n),
    para que deriva da maquina (frequencia, carga) atinja todas igualmente. Devolve
    dict nome -> {'ns_por_op': [um valor por rodada], 'resumo': ...}. Os valores da mesma
    posicao nas listas sao PAREADOS (mesma rodada)."""
    nomes = list(configs)
    for _ in range(aquecimento):
        for nm in nomes:
            _uma(*configs[nm], k, gc_modo)
    saida = {nm: [] for nm in nomes}
    for r in range(n_rep):
        ordem = nomes[r % len(nomes):] + nomes[:r % len(nomes)]
        for nm in ordem:
            saida[nm].append(_uma(*configs[nm], k, gc_modo))
    return {nm: {"ns_por_op": v, "resumo": resumo(v)} for nm, v in saida.items()}


def compara(a, b, n_boot=2000, seed=12345):
    """Razao pareada a/b (listas da mesma rodada). 'distinguivel' = o IC95 da mediana das
    razoes NAO contem 1. Nao e um teste de hipotese formal; e a regra de decisao do projeto."""
    if len(a) != len(b):
        raise ValueError("listas pareadas devem ter o mesmo tamanho")
    r = [x / y for x, y in zip(a, b)]
    ic = bootstrap_ic(r, statistics.median, n_boot, seed) if len(r) > 1 else None
    return {
        "n": len(r),
        "razao_mediana": statistics.median(r),
        "ic95": ic,
        "distinguivel": bool(ic and not (ic[0] <= 1.0 <= ic[1])),
        "a_mediana": statistics.median(a),
        "b_mediana": statistics.median(b),
    }


# --------------------------------------------------------------------------- #
# processo isolado e saida                                                     #
# --------------------------------------------------------------------------- #
_MARCA = "@@JSON@@"
_CODIGO = (
    "import sys, json, importlib\n"
    "kw = json.loads(sys.argv[1])\n"
    "r = getattr(importlib.import_module(sys.argv[2]), sys.argv[3])(**kw)\n"
    "sys.stdout.write('\\n" + _MARCA + "' + json.dumps(r, default=str))\n"
)


def roda_em_processo(alvo, kwargs=None, timeout=None, pasta=None):
    """Executa `modulo:funcao(**kwargs)` num interpretador NOVO (memoria, alocador e caches
    nao herdam nada deste processo) e devolve o que a funcao retornou (precisa ser
    serializavel em JSON). `pasta` entra no PYTHONPATH (padrao: raiz do repositorio).
    Funciona igual em Windows e Linux (usa subprocess, nao fork)."""
    mod, fn = alvo.split(":")
    env = dict(os.environ)
    env["PYTHONPATH"] = (pasta or AQUI) + os.pathsep + env.get("PYTHONPATH", "")
    p = subprocess.run([sys.executable, "-c", _CODIGO, json.dumps(kwargs or {}), mod, fn],
                       capture_output=True, text=True, timeout=timeout, env=env, cwd=pasta or AQUI)
    if p.returncode != 0:
        raise RuntimeError(f"processo filho falhou ({alvo}, codigo {p.returncode}):\n{p.stderr[-2000:]}")
    i = p.stdout.rfind(_MARCA)
    if i < 0:
        raise RuntimeError(f"processo filho nao devolveu JSON ({alvo}); saida:\n{p.stdout[-500:]}")
    return json.loads(p.stdout[i + len(_MARCA):])


def pid():
    """Auxiliar de teste: pid do processo que executa."""
    return {"pid": os.getpid()}


def grava_json(caminho, obj, arquivos=()):
    """Grava {'ambiente': ..., 'dados': obj} em `caminho` (JSON legivel)."""
    os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump({"ambiente": ambiente(arquivos), "dados": obj}, f, indent=1, default=str)
