"""Leitura dos resultados de uma campanha. Reaproveita os leitores de `analise/`."""
import glob
import json
import os
from collections import defaultdict

from ..analise import aa as _aa
from ..analise import teste_tolerancia as T
from .nucleo import CLASSES, OPS, media


def _dados(arq):
    with open(arq, encoding="utf-8") as f:
        return json.load(f)["dados"]


def _ambiente(arq):
    with open(arq, encoding="utf-8") as f:
        return json.load(f).get("ambiente", {})


class Campanha:
    """Resultados carregados de `pasta` (E2, E3, E1, A/A). Cada atributo e um dict {classe: ...}."""

    def __init__(self, pasta):
        self.pasta = pasta
        ex = T.carrega_e2(pasta)
        self.e2 = defaultdict(list)
        for e in ex:
            if e["ordem"] == "sub":
                self.e2[e["classe"]].append(e)
        self.e2 = {c: self.e2[c] for c in CLASSES if c in self.e2}
        self.classes = list(self.e2)
        self.e3 = defaultdict(list)
        for e in T.carrega_e3(pasta):
            self.e3[e["classe"]].append(e)
        self.e1 = defaultdict(list)
        for e in T.carrega_e1(pasta):
            self.e1[e["classe"]].append(e)
        self.aa = _aa.carrega_aa(pasta, "isolado")
        self.estrutural = {}
        for c in self.classes:
            arqs = T.achar(pasta, f"e2_{c}_*_estrutural.json")
            self.estrutural[c] = _dados(arqs[0])["estagios"] if arqs else []
        self.memoria = {}
        for c in self.classes:
            self.memoria[c] = [[k for k in _dados(a)["checkpoints"] if k.get("bytes_malha") is not None]
                               for a in T.achar(pasta, f"e1_{c}_*_memoria.json")]
        # por estagio da subida (E1 memoria, 1a execucao): N, slots, carga, bytes_F (so Numba e dicionarios trazem slots/carga)
        self.subida_e1 = {}
        for c in self.classes:
            arqs = T.achar(pasta, f"e1_{c}_*_memoria.json")
            self.subida_e1[c] = _dados(arqs[0]).get("subida") or [] if arqs else []
        self.memoria_bruta = {}
        for c in self.classes:
            self.memoria_bruta[c] = [_dados(a)["checkpoints"] for a in T.achar(pasta, f"e1_{c}_*_memoria.json")]
        self.rev = {}
        for c in self.classes:
            m = [(_dados(a).get("meta") or {}) for a in T.achar(pasta, f"e1_{c}_*_x*.json") if "logdobrado" not in a]
            self.rev[c] = m
        arq1 = T.achar(pasta, "e2_*_tempo*.json")
        self.ambiente = _ambiente(arq1[0]) if arq1 else {}
        self.config = (_dados(arq1[0])["meta"]["config"] if arq1 else {})
        self.n_estagios = max((len(e["estagios"]) for c in self.e2.values() for e in c), default=0)

    # ---- acessos usados pelos agregadores
    def exec_por_estagio(self, extrator):
        """{classe: {estagio: [valor por execucao]}}; `extrator(estagio_dict, exe)` -> valor ou None"""
        out = {}
        for c, exes in self.e2.items():
            acc = defaultdict(list)
            for e in exes:
                for s in e["estagios"]:
                    v = extrator(s, e)
                    if v is not None:
                        acc[s["estagio"]].append(v)
            out[c] = dict(acc)
        return out

    def n_por_estagio(self):
        """{estagio: [N de cada classe/execucao]}"""
        acc = defaultdict(list)
        for exes in self.e2.values():
            for e in exes:
                for s in e["estagios"]:
                    acc[s["estagio"]].append(s["N"])
        return dict(acc)

    def N(self):
        n = self.n_por_estagio()
        return [media(n[t]) for t in sorted(n)]


def le_corretude(pasta):
    """{A..H: dados}; aceita nomes novos (fuzz_comum.json ...) e antigos (A.json ...)"""
    novos = dict(A="fuzz_comum", B="refino_parcial", C="foco_profundidade", D="refino_uniforme",
                 E="identidade", F="completude", G="exaustivo", H="mutantes")
    out = {}
    for k, nome in novos.items():
        out[k] = None
        for n in (nome, k):
            for p in (os.path.join(pasta, n + ".json"), os.path.join(pasta, "corretude", n + ".json")):
                if os.path.exists(p):
                    with open(p, encoding="utf-8") as f:
                        out[k] = json.load(f)
                    break
            if out[k] is not None:
                break
    return out


def le_chaves(arquivo):
    if not arquivo or not os.path.exists(arquivo):
        return None
    with open(arquivo, encoding="utf-8") as f:
        d = json.load(f)
    return d.get("dados", d)