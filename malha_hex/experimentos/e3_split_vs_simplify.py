"""
e3_split_vs_simplify.py -- E3: custo do split x custo do simplify por estagio.

Mesma subida por estagios do E2 (crescimento.Crescedor). Em cada estagio, m rodadas (+ aquecimento descartadas); em cada rodada,
com os MESMOS alvos para todos os lotes (cada lote expulsa a cache antes do 1o bloco cronometrado; os dois lotes de cada
condicao sao de tipos A e B, ordem sorteada):
  (a) lote normal (par inverso) -> razao simplify/split pareada;
  (b) variante CACHE FRIA: entre os splits e os simplifys percorre um buffer (>= 4x L3) fora do cronometro;
  (c) ABLACAO de on_lattice (instancia com on_lattice == True): mesmos alvos, lotes intercalados
      normal/ablacao/ablacao/normal; razao simplify_ablacao/simplify_normal = custo da checagem de rede;
  (d) operacoes de dict por chamada (DictContador instalado so no fim do estagio, fora do tempo).
Saida: cfg.saida/split_simplify/e3_<classe>_<tag>_x<exec>.json  {meta, estagios:[{estagio,N,carga,bytes_F,lotes:[{normal:{ns_split,
  ns_simplify},fria:{...},abl:{...},k_efetivo}], estrutural:{split,simplify}, rss}]}
"""
import os
import random
import sys
import time

from malha_hex.experimentos.comum import configuracao as C
from malha_hex.experimentos.comum import contagem
from malha_hex.experimentos.comum import crescimento as G
from malha_hex.experimentos.comum import medida
from malha_hex.experimentos.comum import memoria
from malha_hex.experimentos.comum import sondas

PACOTE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # pasta do pacote (nuvem/, experimentos/, ...)

ARQS = ["nuvem/__init__.py", "nuvem/pontilhada.py", "nuvem/slots.py", "nuvem/byte.py", "nuvem/chave_inteira.py", "nuvem/chave_float.py", "nuvem/ordenada.py",
        "experimentos/comum/crescimento.py", "experimentos/comum/sondas.py", "experimentos/comum/contagem.py", "experimentos/comum/configuracao.py", "experimentos/e3_split_vs_simplify.py"]


def mede_estagio(m, cfg, rng, buf):
    lotes = []
    ca = {}
    estr = "hex" if cfg.estrato == "ambos" else cfg.estrato
    for j in range(cfg.m + cfg.aquecimento):
        alv, _e, ke = sondas.escolhe_alvos(m, cfg.k, estr, rng, cfg.R, ca)
        ordem = ["normal", "abl", "abl", "normal"] if j % 2 == 0 else ["abl", "normal", "normal", "abl"]
        r = {"normal": [], "abl": []}
        tipos = {"normal": sondas.tipos_do_par(rng), "abl": sondas.tipos_do_par(rng)}      # um lote A e um B por condicao
        for qual in ordem:
            tp = tipos[qual].pop(0)
            if qual == "abl":
                with sondas.ablacao(m):
                    r["abl"].append(sondas.lote_par(m, alv, cfg.gc_modo, tipo=tp))
            else:
                r["normal"].append(sondas.lote_par(m, alv, cfg.gc_modo, tipo=tp))
        fria = sondas.lote_par(m, alv, cfg.gc_modo, cache_fria_buf=buf) if buf is not None else None

        def med(lst, c):
            v = [x[c] for x in lst if x[c] is not None]
            return sum(v) / len(v) if v else None
        if j >= cfg.aquecimento:
            lotes.append(dict(
                k_efetivo=ke,
                ok=all(x["ok"] for x in r["normal"] + r["abl"]) and (fria is None or fria["ok"]),
                normal=dict(ns_split=med(r["normal"], "ns_split"), ns_simplify=med(r["normal"], "ns_simplify"),
                            **{c: med(r["normal"], c) for c in sondas.CELULAS}),
                abl=dict(ns_split=med(r["abl"], "ns_split"), ns_simplify=med(r["abl"], "ns_simplify"),
                         **{c: med(r["abl"], c) for c in sondas.CELULAS}),
                fria=(dict(ns_split=fria["ns_split"], ns_simplify=fria["ns_simplify"],
                           **{c: fria[c] for c in sondas.CELULAS}) if fria else None),
                bruto=dict(normal=r["normal"], abl=r["abl"], fria=fria)))       # numeros na integra (por lote)
    # operacoes de dict (fora do tempo): troca F por contador e volta
    alv, _e, ke = sondas.escolhe_alvos(m, cfg.k, estr, rng, cfg.R, ca)
    original = m.F
    cont = contagem.instala(m)
    o = contagem.ops_por_chamada(m, alv)
    m.F = original
    return dict(lotes=lotes, estrutural=dict(split=contagem.resumo(o["split"]),
                                             simplify=contagem.resumo(o["simplify"]), k_efetivo=ke))


def roda(cfg):
    cfg.valida()
    t_ini = time.time()
    rng = random.Random(cfg.semente + 1000 * cfg.exec_id)
    sondas.configura_expulsao(cfg.buffer_cache_mb)
    m = G.cria_malha(cfg)
    g = G.Crescedor(m, cfg, rng=random.Random(cfg.semente + 7919 * cfg.exec_id))
    medida._custo_relogio()
    buf = sondas.buffer_cache(cfg.buffer_cache_mb) if cfg.variante_cache_fria else None
    estagios, ant, parcial, motivo = [], None, False, None
    for i in range(cfg.estagios_total):
        info = g.estagio()
        info["rss"] = memoria.rss_bytes()
        info.update(mede_estagio(m, cfg, rng, buf))
        estagios.append(info)
        if g.esgotado:
            parcial, motivo = True, "malha_esgotada"; break
        if G.guarda_ram(ant, info, cfg.limite_ram_gb * 1e9, info["rss"]):
            parcial, motivo = True, "limite_ram"; break
        ant = info
    obj = dict(meta=dict(config=C.para_dict(cfg), parcial=parcial, motivo_parada=motivo,
                         t_total_s=time.time() - t_ini), estagios=estagios)
    caminho = os.path.join(cfg.saida, "split_simplify", f"e3_{cfg.classe}_{cfg.tag or 'x'}_x{cfg.exec_id}.json")
    medida.grava_json(caminho, obj, [os.path.join(PACOTE_DIR, a) for a in ARQS])
    obj["caminho"] = caminho
    return obj


if __name__ == "__main__":
    c = C.da_linha_de_comando(sys.argv[1:], "E3: split x simplify por estagio")
    r = roda(c)
    print(r["caminho"], "estagios:", len(r["estagios"]), "parcial:", r["meta"]["parcial"])
