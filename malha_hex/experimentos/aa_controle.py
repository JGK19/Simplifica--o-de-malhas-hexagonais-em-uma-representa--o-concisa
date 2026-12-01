"""
aa_controle.py -- A/A do grupo de controle.

Objetivo: verificar que o pipeline estatistico reconhece "tempo constante" quando ele e constante por construcao,
medir o ruido do aparato (distribuicao de beta sob a nula), testar a normalidade dos beta_r e fixar o piso de epsilon.

Uma EXECUCAO = um processo. Duas malhas pequenas e identicas em estrutura (nivel cfg.nivel_controle, objetos distintos):
a "falsa-alvo" (ocupa o lugar do alvo) e o controle. Em cada estagio mede-se exatamente como no E2
(e2_tempo_vs_tamanho.mede_estagio: m rodadas de 4 lotes de k pares split+simplify, ABBA/BAAB, lotes de tipos A e B, aquecimento descartado).
Como as duas malhas tem o mesmo tamanho em todos os estagios, o efeito verdadeiro de N e zero.

Modos (cfg.aa_modo):
  'isolado'  so as duas malhas pequenas no processo; o rotulo N de cada estagio vem de cfg.aa_N (padrao: os N do
             piloto P3). Mede o ruido do aparato sem a malha grande.
  'ao_lado'  a malha grande da classe cresce no processo com a configuracao de crescimento de cfg (a mesma do E2),
             mas NAO e medida; em cada estagio mede-se o par pequeno. O rotulo N e o tamanho da malha grande.
             Se beta difere do modo isolado, a malha grande (pressao de cache/memoria) contamina o controle.

Saida: cfg.saida/controle_aa/aa_<classe>_<tag>_x<exec>_<aa_modo>.json, no MESMO formato do E2 (teste_tolerancia.py reaproveita
serie(), beta_rho() e teste_B()): estagios[{estagio,nivel,N,lotes:[{alvo,controle,ordem}],...}].
"""
import gc
import os
import random
import sys
import time

from malha_hex.experimentos.comum import configuracao as C
from malha_hex.experimentos.comum import crescimento as G
from malha_hex.experimentos import e2_tempo_vs_tamanho as E2
from malha_hex.experimentos.comum import medida
from malha_hex.experimentos.comum import memoria
from malha_hex.experimentos.comum import sondas

PACOTE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # pasta do pacote (nuvem/, experimentos/, ...)

ARQS = ["nuvem/__init__.py", "nuvem/pontilhada.py", "nuvem/slots.py", "nuvem/byte.py", "nuvem/chave_inteira.py", "nuvem/chave_float.py", "nuvem/ordenada.py",
        "experimentos/comum/crescimento.py", "experimentos/comum/sondas.py", "experimentos/comum/configuracao.py", "experimentos/e2_tempo_vs_tamanho.py", "experimentos/aa_controle.py"]
N_P3 = [43, 139, 545, 2103, 8313, 32999, 116024, 218298, 348679, 491549]   # N dos estagios do piloto P3 (10 estagios)
# 12 estagios (campanha C5): N medio de cada estagio do E2 da C5 (os 6 primeiros sao identicos em todas as execucoes)
N_P3_12 = [43, 139, 545, 2103, 8313, 32999, 116082, 217948, 348589, 491358, 639414, 791714]


def _mede(falso, ctl, cfg, rng, info):
    reab = gc.isenabled()
    if reab and cfg.gc_modo == "off":
        gc.collect()
        gc.disable()
    try:
        t0 = time.time()
        info.update(E2.mede_estagio(falso, ctl, cfg, rng, info, None))
        info["t_medida_s"] = time.time() - t0
    finally:
        if reab:
            gc.enable()


def roda(cfg):
    cfg.valida()
    t_ini = time.time()
    rng = random.Random(cfg.semente + 1000 * cfg.exec_id)
    sondas.configura_expulsao(cfg.buffer_cache_mb)
    falso = G.constroi_controle(cfg)
    ctl = G.constroi_controle(cfg)
    medida._custo_relogio()
    estagios, parcial, motivo = [], False, None
    if cfg.aa_modo == "isolado":
        if cfg.aa_N:
            rotulos = list(cfg.aa_N)
        elif cfg.estagios_total == len(N_P3):
            rotulos = list(N_P3)
        elif cfg.estagios_total == len(N_P3_12):
            rotulos = list(N_P3_12)
        else:   # o A/A tem de ter o MESMO numero de estagios do E2 (n pontos da regressao); sem rotulos conhecidos, para
            raise SystemExit(f"A/A isolado: sem rotulos de N para {cfg.estagios_total} estagios; passe cfg.aa_N")
        n_f = len(falso.F)
        for i, N in enumerate(rotulos):
            info = dict(estagio=i, nivel=i + 1, N=N, bytes_F=memoria.bytes_malha(falso.F), slots=None,
                        carga=None, N_pequena=n_f, rss=None)
            _mede(falso, ctl, cfg, rng, info)
            estagios.append(info)
            print(f"  estagio {i}: N(rotulo)={N:,}; medido em {info['t_medida_s']:.1f}s", flush=True)
    else:
        m = G.cria_malha(cfg)
        g = G.Crescedor(m, cfg, rng=random.Random(cfg.semente + 7919 * cfg.exec_id))
        limite = cfg.limite_ram_gb * 1e9
        ant = None
        for i in range(cfg.estagios_total):
            info = g.estagio()
            info["rss"] = memoria.rss_bytes()
            info["N_pequena"] = len(falso.F)
            print(f"  estagio {i}: N={info['N']:,} construido em {info['t_construcao_s']:.1f}s", end="", flush=True)
            _mede(falso, ctl, cfg, rng, info)
            print(f"; medido em {info['t_medida_s']:.1f}s", flush=True)
            estagios.append(info)
            if g.esgotado:
                parcial, motivo = True, "malha_esgotada"
                break
            if G.guarda_ram(ant, info, limite, info["rss"]):
                parcial, motivo = True, "limite_ram"
                break
            ant = info
    obj = dict(meta=dict(config=C.para_dict(cfg), parcial=parcial, motivo_parada=motivo,
                         t_total_s=time.time() - t_ini), estagios=estagios)
    nome = f"aa_{cfg.classe}_{cfg.tag or 'x'}_x{cfg.exec_id}_{cfg.aa_modo}.json"
    caminho = os.path.join(cfg.saida, "controle_aa", nome)
    medida.grava_json(caminho, obj, [os.path.join(PACOTE_DIR, a) for a in ARQS])
    obj["caminho"] = caminho
    return obj


if __name__ == "__main__":
    c = C.da_linha_de_comando(sys.argv[1:], "A/A do controle")
    r = roda(c)
    print(r["caminho"], "estagios medidos:", len(r["estagios"]), "parcial:", r["meta"]["parcial"])
