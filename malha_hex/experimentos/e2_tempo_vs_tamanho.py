"""
e2_tempo_vs_tamanho.py -- E2: custo por operacao x tamanho da malha.

Uma EXECUCAO = um processo: cria a malha (classe cfg.classe), cresce por estagios (crescimento.Crescedor)
e, em cada estagio, mede m RODADAS (+ cfg.aquecimento descartadas). Uma rodada (sondas.rodada) = 4 lotes de PAR INVERSO
(k splits + k simplifys inversos, sondas.lote_par): 2 na malha alvo e 2 na malha de CONTROLE de tamanho fixo, na ordem ABBA ou
BAAB. Os dois lotes de cada malha sao de tipos diferentes (A: splits frios, simplifys quentes; B: simplifys frios, splits quentes),
em ordem sorteada. Por estagio: m*2 lotes medidos por malha. A construcao nao e cronometrada.

Modos (cfg.modo): 'tempo' (principal) e 'estrutural' (DictContador instalado em F: operacoes de dict por
chamada, nao cronometrado). cfg.ordem 'subida' mede todos os estagios na mesma execucao; 'aleatoria' mede
SO cfg.estagio_unico (reconstroi o estado do zero, sem medir, com a mesma semente => mesmo estado).

Saida (JSON em cfg.saida/tempo/e2_<classe>_<tag>_x<exec>_<modo>[_e<estagio>].json):
 {meta:{config,parcial,motivo_parada,t_total_s}, estagios:[{estagio,nivel,N,bytes_F,slots,carga,hist_escalas,
   prof_max,prof_media,ops_feitas,ops_forcadas,parcial,rss,t_construcao_s,t_medida_s,
   lotes:[{alvo:{ns_split,ns_simplify,ok,k_efetivo,repetido},controle:{...},ordem}],
   acessos_puros:{ns_acerto,ns_falha,n}, escalas_alvo:{...}, assinatura_ok, estrutural:{split,simplify}}]}
"""
import os
import random
import sys
import time
from collections import Counter

from malha_hex.experimentos.comum import configuracao as C
from malha_hex.experimentos.comum import contagem
from malha_hex.experimentos.comum import crescimento as G
from malha_hex.experimentos.comum import medida
from malha_hex import leitura
from malha_hex.experimentos.comum import memoria
from malha_hex.experimentos.comum import sondas

PACOTE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # pasta do pacote (nuvem/, experimentos/, ...)

ARQS = ["nuvem/__init__.py", "nuvem/pontilhada.py", "nuvem/slots.py", "nuvem/byte.py", "nuvem/chave_inteira.py", "nuvem/chave_float.py", "nuvem/ordenada.py",
        "experimentos/comum/crescimento.py", "experimentos/comum/sondas.py", "experimentos/comum/contagem.py", "experimentos/comum/configuracao.py", "experimentos/e2_tempo_vs_tamanho.py"]
ASSINATURA_ATE_N = 500_000


def mede_estagio(m, ctl, cfg, rng, info, buf):
    """Mede um estagio: m lotes (+aquecimento descartados). Devolve dict com lotes, acessos puros, etc."""
    N0 = len(m.F)
    ca, cc = {}, {}      # caches de alvos por estagio (a malha e restaurada a cada lote)
    sig = leitura.assinatura(m) if N0 <= ASSINATURA_ATE_N else None
    estratos = ["hex", "borda"] if cfg.estrato == "ambos" else [cfg.estrato]
    saida = {}
    lotes = []
    escalas = Counter()
    for j in range(cfg.m + cfg.aquecimento):
        ordem = "ABBA" if j % 2 == 0 else "BAAB"
        r = sondas.rodada(m, ctl, rng, cfg.k, estratos[0], ordem, cfg.R, cfg.gc_modo,
                          cache_fria_buf=None, k_controle=cfg.k, cache_alvo=ca, cache_ctl=cc)
        if j >= cfg.aquecimento:
            lotes.append(r)
    # estrato secundario 'borda' (so se ha candidatos suficientes)
    sec = None
    if cfg.estrato == "ambos":
        a, _e, ke = sondas.escolhe_alvos(m, cfg.k, "borda", rng, cfg.R, ca)
        if ke >= cfg.k_min_borda:
            sec = []
            for j in range(cfg.m):
                a, _e, ke = sondas.escolhe_alvos(m, cfg.k, "borda", rng, cfg.R, ca)
                a2, _e2, _k2 = sondas.escolhe_alvos(m, cfg.k, "borda", rng, cfg.R, ca)
                sec.append(sondas.lote_pareado(m, a, a2, cfg.gc_modo, rng))     # um lote A e um B (media = frio/quente)
    # cache fria (variante): lotes extras so no alvo
    fria = None
    if cfg.variante_cache_fria:
        fria = []
        for j in range(cfg.m):
            a, _e, ke = sondas.escolhe_alvos(m, cfg.k, estratos[0], rng, cfg.R, ca)
            fria.append(sondas.lote_par(m, a, cfg.gc_modo, cache_fria_buf=buf))
    a, e, ke = sondas.escolhe_alvos(m, cfg.k_acessos, estratos[0], rng, cfg.R, ca)
    escalas.update(e)
    puros = contagem.acessos_puros(m, a if a else list(m.F)[:cfg.k_acessos], cfg.k_acessos, rng, cfg.gc_modo)
    saida["lotes"] = lotes
    saida["borda"] = sec
    saida["cache_fria"] = fria
    saida["acessos_puros"] = puros
    saida["escalas_alvo"] = {str(k): v for k, v in sorted(escalas.items())}
    saida["assinatura_ok"] = (leitura.assinatura(m) == sig) if sig is not None else None
    saida["len_ok"] = len(m.F) == N0
    return saida


def mede_estrutural(m, cfg, rng):
    if not contagem.e_contador(m.F):
        raise RuntimeError("malha sem DictContador")
    a, _e, ke = sondas.escolhe_alvos(m, cfg.k, cfg.estrato if cfg.estrato != "ambos" else "hex", rng, cfg.R)
    o = contagem.ops_por_chamada(m, a)
    return dict(split=contagem.resumo(o["split"]), simplify=contagem.resumo(o["simplify"]), k_efetivo=ke)


def roda(cfg):
    cfg.valida()
    if cfg.modo == "memoria":
        raise ValueError("modo memoria so existe no E1 (e1_ciclo)")
    t_ini = time.time()
    rng = random.Random(cfg.semente + 1000 * cfg.exec_id)           # alvos dos lotes
    rng_cresc = random.Random(cfg.semente + 7919 * cfg.exec_id)      # ordem de construcao
    sondas.configura_expulsao(cfg.buffer_cache_mb)
    m = G.cria_malha(cfg)
    if cfg.modo == "estrutural":
        contagem.instala(m)
    g = G.Crescedor(m, cfg, rng=rng_cresc)
    ctl = None
    buf = None
    if cfg.modo == "tempo":
        ctl = G.constroi_controle(cfg)
        medida._custo_relogio()
        if cfg.variante_cache_fria:
            buf = sondas.buffer_cache(cfg.buffer_cache_mb)
    estagios = []
    ant = None
    parcial, motivo = False, None
    alvo_unico = cfg.estagio_unico if cfg.ordem == "aleatoria" else None
    total = cfg.estagios_total
    limite = cfg.limite_ram_gb * 1e9
    for i in range(total):
        medir = (alvo_unico is None) or (i == alvo_unico)
        info = g.estagio()
        info["rss"] = memoria.rss_bytes()
        print(f"  estagio {i}: N={info['N']:,} construido em {info['t_construcao_s']:.1f}s"
              + ("" if medir else " (nao medido)"), end="", flush=True)
        if medir:
            t0 = time.time()
            if cfg.modo == "tempo":
                import gc
                reab = gc.isenabled()
                if reab and cfg.gc_modo == "off":
                    gc.collect()
                    gc.disable()      # uma coleta por estagio, nao uma por lote
                try:
                    info.update(mede_estagio(m, ctl, cfg, rng, info, buf))
                finally:
                    if reab:
                        gc.enable()
            else:
                info["estrutural"] = mede_estrutural(m, cfg, rng)
            info["t_medida_s"] = time.time() - t0
            print(f"; medido em {info['t_medida_s']:.1f}s", end="", flush=True)
            info["ordem_medida"] = len([e for e in estagios if "t_medida_s" in e])
            estagios.append(info)
        print(flush=True)
        if g.esgotado:
            motivo = "malha_esgotada"
            parcial = True
            break
        if alvo_unico is not None and i >= alvo_unico:
            break
        if G.guarda_ram(ant, info, limite, info["rss"]):
            parcial, motivo = True, "limite_ram"
            break
        ant = info
    obj = dict(meta=dict(config=C.para_dict(cfg), parcial=parcial, motivo_parada=motivo,
                         t_total_s=time.time() - t_ini), estagios=estagios)
    sufixo = f"_e{alvo_unico}" if alvo_unico is not None else ""
    nome = f"e2_{cfg.classe}_{cfg.tag or 'x'}_x{cfg.exec_id}_{cfg.modo}{sufixo}.json"
    caminho = os.path.join(cfg.saida, "tempo", nome)
    medida.grava_json(caminho, obj, [os.path.join(PACOTE_DIR, a) for a in ARQS])
    obj["caminho"] = caminho
    return obj


if __name__ == "__main__":
    c = C.da_linha_de_comando(sys.argv[1:], "E2: custo por operacao x tamanho da malha")
    r = roda(c)
    print(r["caminho"], "estagios medidos:", len(r["estagios"]), "parcial:", r["meta"]["parcial"])
