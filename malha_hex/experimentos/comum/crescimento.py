"""
crescimento.py -- motor de crescimento da malha por ESTAGIOS.

Cada estagio faz splits (refine_rborder) ate uma condicao de parada; entre estagios o experimento mede.
A construcao NAO e cronometrada (exceto, no E1, a serie secundaria com cronometra=True).

Crescedor(mesh, cfg, rng=None, registra=False, cronometra=False, lote=0)
    .estagio()   executa o proximo estagio; devolve dict com
                 estagio, nivel, N, bytes_F, slots, carga, ops_feitas, ops_forcadas, prof_max, prof_media,
                 hist_escalas, t_construcao_s, parcial (passada interrompida), esgotado, e (se cronometra)
                 'lotes_ns': [(n_ops, ns_total_liquido), ...] dos splits PLANEJADOS do estagio.
    .log         array('d') (re, im) (ou array('q') com chave int) de cada anchor refinada na ordem (se registra=True), inclusive os
                 splits forcados pelo balanceamento; .flags (bytearray) marca 0 planejada / 1 forcada, uma por operacao

Regime U (uniforme), regras de parada do estagio (ver configuracao):
    max_ops=None, alvos_N=None : uma passada global do nivel corrente completa (estagio = nivel)
    max_ops=int,  alvos_N=None : max_ops splits OU fim da passada
    alvos_N=lista              : len(F) >= alvos_N[i] (a passada continua no nivel seguinte se acabar), com
                                 teto max_ops por estagio, se dado.
Candidatos de uma passada de nivel lim: alvos refinaveis (hexagonos e semis de borda) com escala
equivalente < lim (mesma regra de malhas.refina_uniforme), sorteados (semente) ou em ordem espacial.
Se o estagio termina no meio da passada e cfg.balancear, roda ate cfg.passadas_balanco passadas de
balanceamento forcado (balanco.passada); os splits forcados vao em ops_forcadas.
Regime F (foco): estagio i amplia a escala maxima para i+1 (refina onde dist*2^e < kappa), com balanceamento.
Regime M: n estagios uniformes (cfg.nivel_uniforme_antes_do_foco) e depois estagios de foco.
"""
import gc
import random
import sys
import time
from array import array
from collections import Counter

from malha_hex.util import balanco
from malha_hex.experimentos.comum import medida
from malha_hex import leitura
from malha_hex.util import malhas
from malha_hex.util.malhas import escala_eq

_BASE_DICT = 96  # bytes fixos do objeto de chaves de um dict (CPython 3.13, chaves nao-str: 24 B por entrada)


def _idx_bytes(slots):
    return 1 if slots <= 128 else 2 if slots <= 2 ** 15 else 4 if slots <= 2 ** 31 else 8


LIMITE_5_BITS = ("byte", "intkey", "floatkey", "sorted", "numba")   # classes que guardam s em 5 bits (R <= 31)


def slots_do_dict(F):
    """Numero estimado de posicoes (potencia de 2) da tabela de F, deduzido de sys.getsizeof (modelo
    do CPython 3.13: 96 + bytes_do_indice*slots + 24*(2*slots//3)). Aproximado em outras versoes."""
    s = sys.getsizeof(F)
    melhor, erro = 8, None
    for j in range(3, 41):
        slots = 2 ** j
        pred = _BASE_DICT + _idx_bytes(slots) * slots + 24 * ((slots * 2) // 3)
        e = abs(pred - s)
        if erro is None or e < erro:
            melhor, erro = slots, e
        if pred > s * 4:
            break
    return melhor


def cria_malha(cfg, N=None, R=None):
    return leitura.cria(cfg.classe, R if R is not None else cfg.R, N if N is not None else cfg.N_base, cfg.L,
                        vista=False)      # chave inteira: malha NATIVA (as operacoes medidas sao as da classe)


def aquece(cfg):
    """Execucao DESCARTADA antes de uma medida que e uma unica trajetoria (E1): refina e depois simplifica, numa malha
    descartavel da mesma classe, ate passar do limite de carga que dispara o crescimento da tabela (1500 faces). Assim a
    primeira chamada de cada rotina (no numba: carga do codigo compilado) nao cai numa regiao cronometrada. E o analogo do lote
    de aquecimento descartado do E2/E3, que aqui nao cabe: a trajetoria do E1 nao se repete. Vale para todas as classes."""
    from malha_hex.experimentos.comum import sondas
    m = cria_malha(cfg)
    rnd = random.Random(0)
    feitos = []
    for _ in range(200):
        if len(m.F) >= 1500:
            break
        alv, _e, _k = sondas.escolhe_alvos(m, 40, "hex", rnd, cfg.R, {})
        if not alv:
            break
        for c in alv:
            m.refine_rborder(c)
        feitos += alv
    for c in reversed(feitos):
        m.simplify_rborder(c)


class Crescedor:
    def __init__(self, mesh, cfg, rng=None, registra=False, cronometra=False, lote=0):
        self.m = mesh
        self.cfg = cfg
        self.rng = rng if rng is not None else random.Random(cfg.semente)
        self.nivel = 0
        self.pendentes = []
        self.pass_aberta = False
        self.estagio_i = 0
        self.ops_total = 0
        self.esgotado = False
        # ordem espacial (re, im); a chave int e monotona nessa ordem (a_fx no campo alto, b' no baixo)
        self._ordem = (lambda z: z) if leitura.chave_inteira(mesh) else (lambda z: (z.real, z.imag))
        self._cint = leitura.chave_inteira(mesh)   # chave int: o log guarda UMA entrada ('q') por face; complex: duas ('d')
        self.log = (array(getattr(mesh, "LOG_TIPO", "q") if self._cint else "d")) if registra else None
        self.flags = bytearray() if registra else None     # uma entrada por operacao registrada: 0 planejada, 1 forcada pelo balanceamento
        self.cronometra = cronometra
        self.lote = lote
        self._lotes = None
        self._lote_n = 0
        self._lote_ns = 0.0
        self._foco = None
        self._custo = None
        self.gancho = None       # opcional: funcao chamada a cada `gancho_cada` splits (so sem cronometro)
        self.gancho_cada = 0

    # ------------------------------------------------------------------ passada uniforme
    def _elegivel(self, c, lim):
        m = self.m
        if c not in m.F or not leitura.tipo_alvo(m, c) or not balanco.pode_refinar(m, c):
            return False
        e = escala_eq(m, c)
        return e is not None and e < lim

    def _abre_passada(self):
        m, cfg = self.m, self.cfg
        for lim in range(self.nivel + 1, cfg.R + 2):
            lista = [c for c in leitura.alvos(m) if balanco.pode_refinar(m, c)
                     and (escala_eq(m, c) is not None) and escala_eq(m, c) < lim]
            if lista:
                if cfg.ordem_candidatos == "aleatoria":
                    self.rng.shuffle(lista)
                else:
                    lista.sort(key=self._ordem, reverse=True)  # pop() leva o menor primeiro
                self.pendentes = lista
                self.nivel = lim
                self.pass_aberta = True
                return True
        return False

    def _refina(self, c):
        m = self.m
        if self.cronometra:
            pc = time.perf_counter_ns
            t0 = pc()
            m.refine_rborder(c)
            t1 = pc()
            self._lote_ns += t1 - t0 - self._custo
            self._lote_n += 1
            if self._lote_n >= self.lote:
                self._lotes.append((self._lote_n, self._lote_ns))
                self._lote_n, self._lote_ns = 0, 0.0
        else:
            m.refine_rborder(c)
            if self.gancho is not None and (self.ops_total + 1) % self.gancho_cada == 0:
                self.gancho(self)
        self._anota(c, 0)
        self.ops_total += 1

    def _anota(self, c, forcada):
        if self.log is not None:
            if self._cint:
                self.log.append(c)
            else:
                self.log.append(c.real)
                self.log.append(c.imag)
            self.flags.append(forcada)

    def _registra_forcada(self, x):
        """Split forcado pelo balanceamento: entra no log (para o E1 desfazer em ordem inversa) com flag 1. Nao e cronometrado."""
        self._anota(x, 1)
        self.ops_total += 1
        if self.gancho is not None and not self.cronometra and self.ops_total % self.gancho_cada == 0:
            self.gancho(self)

    def _estagio_avanca(self):
        """P3: o estagio sobe UM nivel (lim = nivel+1) e refina, em ordem sorteada, ate max_ops faces dentre as
        refinaveis com escala equivalente < lim; o que sobrar do nivel e abandonado (a proxima passada
        recalcula os candidatos). Sem max_ops equivale a uma passada global completa."""
        cfg, m = self.cfg, self.m
        self.nivel += 1
        lim = self.nivel
        lista = [c for c in leitura.alvos(m) if balanco.pode_refinar(m, c)
                 and (escala_eq(m, c) is not None) and escala_eq(m, c) < lim]
        if cfg.ordem_candidatos == "aleatoria":
            self.rng.shuffle(lista)
        else:
            lista.sort(key=self._ordem)
        if not lista:
            self.nivel -= 1
            self.esgotado = True
            self.pendentes = []
            return 0
        teto = cfg.max_ops
        feitas = 0
        for idx, c in enumerate(lista):
            if teto is not None and feitas >= teto:
                self.pendentes = lista[idx:]
                break
            if self._elegivel(c, lim):
                self._refina(c)
                feitas += 1
        else:
            self.pendentes = []
        return feitas

    def _estagio_uniforme(self):
        if self.cfg.avanca_nivel:
            return self._estagio_avanca()
        cfg, m = self.cfg, self.m
        i = self.estagio_i
        alvo = cfg.alvos_N[i] if cfg.alvos_N else None
        teto = cfg.max_ops
        feitas = 0
        while True:
            if alvo is not None and len(m.F) >= alvo:
                break
            if teto is not None and feitas >= teto:
                break
            if not self.pendentes:
                if self.pass_aberta:
                    self.pass_aberta = False
                    if alvo is None:
                        break
                if not self._abre_passada():
                    self.esgotado = True
                    break
            c = self.pendentes.pop()
            if self._elegivel(c, self.nivel):
                self._refina(c)
                feitas += 1
        return feitas

    def _balanceia(self):
        forcadas = 0
        for _ in range(self.cfg.passadas_balanco):
            f, _p = balanco.passada(self.m, self._registra_forcada if self.log is not None else None)
            forcadas += f
            if f == 0:
                break
        return forcadas

    # ------------------------------------------------------------------ foco
    def _foco_z0(self):
        if self._foco is None:
            self._foco = malhas.foco_borda(self.m) if self.cfg.foco_modo == "borda" else malhas._foco_padrao(self.m)
        return self._foco

    def _estagio_foco(self, emax):
        m, cfg = self.m, self.cfg
        z0 = self._foco_z0()
        feitas = 0
        for _ in range(256):
            lista = []
            for c in malhas._alvos_refinaveis(m):
                e = escala_eq(m, c)
                if e is not None and e < emax and malhas._dist(m, c, z0) * (2 ** e) < cfg.kappa:
                    lista.append(c)
            n = 0
            for c in lista:
                if c in m.F and leitura.tipo_alvo(m, c) and balanco.pode_refinar(m, c):
                    e = escala_eq(m, c)
                    if e is not None and e < emax and malhas._dist(m, c, z0) * (2 ** e) < cfg.kappa:
                        self._refina(c)
                        n += 1
            feitas += n
            if n == 0:
                break
        return feitas

    # ------------------------------------------------------------------ estagio
    def estagio(self):
        cfg, m = self.cfg, self.m
        if self._custo is None:
            self._custo = medida._custo_relogio()
        if self.cronometra:
            self._lotes, self._lote_n, self._lote_ns = [], 0, 0.0
        t0 = time.perf_counter()
        reabilita_gc = gc.isenabled()
        if not (self.cronometra and cfg.gc_modo == "on"):
            gc.disable()  # a construcao nao e cronometrada e nao cria ciclos: o GC so custaria tempo
        try:
            return self._estagio(t0)
        finally:
            if reabilita_gc:
                gc.enable()

    def _estagio(self, t0):
        cfg, m = self.cfg, self.m
        i = self.estagio_i
        forcadas = 0
        parcial = False
        n_unif = cfg.nivel_uniforme_antes_do_foco if cfg.regime == "M" else (0 if cfg.regime == "F" else 10 ** 9)
        if i < n_unif:
            feitas = self._estagio_uniforme()
            parcial = bool(self.pendentes)
            if cfg.balancear and parcial:
                forcadas = self._balanceia()
        else:
            emax = (i - n_unif) + 1 + (cfg.nivel_uniforme_antes_do_foco if cfg.regime == "M" else 0)
            feitas = self._estagio_foco(emax)
            self.nivel = emax
            if cfg.balancear:
                forcadas = self._balanceia()
        if self.cronometra and self._lote_n:
            self._lotes.append((self._lote_n, self._lote_ns))
            self._lote_n, self._lote_ns = 0, 0.0
        info = self.fotografia()
        info.update(estagio=i, nivel=self.nivel, ops_feitas=feitas, ops_forcadas=forcadas, parcial=parcial,
                    esgotado=self.esgotado, t_construcao_s=time.perf_counter() - t0)
        if self.cronometra:
            info["lotes_ns"] = self._lotes
        self.estagio_i += 1
        return info

    def fotografia(self):
        m = self.m
        h = Counter()
        soma = n = 0
        for _c, t, s in leitura.faces(m):
            if t == 6:
                h[s] += 1
                soma += s
                n += 1
        if hasattr(m.F, "carga"):       # SortedStore: sem tabela hash, carga = ocupacao media dos blocos; NumbaF: slots = capacidade da tabela, carga = n/capacidade
            slots, carga = (m.F.capacidade() if hasattr(m.F, "capacidade") else None), m.F.carga()
        else:
            slots = slots_do_dict(m.F)
            carga = len(m.F) / slots
        return dict(N=len(m.F), bytes_F=sys.getsizeof(m.F), slots=slots, carga=carga,
                    hist_escalas={str(k): v for k, v in sorted(h.items())},
                    prof_max=max(h) if h else 0, prof_media=(soma / n) if n else 0.0)


def cresce_ate_estagio(cfg, estagio, rng=None, registra=False):
    """Constroi uma malha nova e roda os estagios 0..estagio (sem medir). Devolve (mesh, Crescedor, infos)."""
    m = cria_malha(cfg)
    g = Crescedor(m, cfg, rng=rng, registra=registra)
    infos = []
    for _ in range(estagio + 1):
        infos.append(g.estagio())
        if g.esgotado:
            break
    return m, g, infos


def constroi_controle(cfg):
    """Malha de controle de tamanho fixo: refino uniforme global ate cfg.nivel_controle (sem balanco)."""
    m = cria_malha(cfg)
    from malha_hex.experimentos.comum.configuracao import de_dict, para_dict
    d = para_dict(cfg)
    d.update(regime="U", max_ops=None, alvos_N=None, balancear=False, n_estagios=cfg.nivel_controle,
             ordem_candidatos="espacial")
    c2 = de_dict(d)
    g = Crescedor(m, c2)
    for _ in range(cfg.nivel_controle):
        g.estagio()
    return m


def limite_teorico(classe, N=2, R_max=60, z0=complex(0.3137, 0.2713)):
    """Maior profundidade s em que as operacoes continuam EXATAS em torno de uma ancora com muitos bits
    fracionarios. Refina em direcao a z0 (sempre o hexagono mais proximo) e, a cada profundidade, confere:
    (1) o roundtrip refine_rborder/simplify_rborder do hexagono mais fundo devolve a mesma malha;
    (2) os 6 vizinhos A(c,s,k) sao distintos entre si e de c, e c esta na rede (on_lattice).
    Para a Byte o limite e o dos 5 bits da classe (s <= 31), que levanta ValueError.
    Devolve dict(s_max, motivo)."""
    R = min(R_max, 31) if classe in LIMITE_5_BITS else R_max
    m = leitura.cria(classe, R, N, 1.0)
    s_ok = 0
    motivo = "R_max"
    for passo in range(R + 1):
        alvos = [c for c in leitura.alvos(m) if leitura.par(m, c)[0] == 6 and balanco.pode_refinar(m, c)]
        if not alvos:
            motivo = "sem_alvo_refinavel"
            break
        c = min(alvos, key=lambda z: malhas._dist(m, z, z0))
        t, s = leitura.par(m, c)
        try:
            antes = leitura.snapshot(m)
            m.refine_rborder(c)
            depois = leitura.snapshot(m)
            viz = {m.A(c, s + 1, k) for k in range(6)}
            ok_dist = len(viz) == 6 and c not in viz
            ok_rede = bool(m.on_lattice(c, s + 1))
            r = m.simplify_rborder(c)
            volta = leitura.snapshot(m) == antes
        except (ValueError, AssertionError, OverflowError) as e:
            motivo = f"excecao:{type(e).__name__}"
            break
        if not (ok_dist and ok_rede and volta and r is True):
            motivo = "roundtrip_ou_rede_falhou"
            break
        m.refine_rborder(c)  # mantem a malha refinada e segue em profundidade
        s_ok = s + 1
        if s + 1 >= (R if classe not in LIMITE_5_BITS else 31):
            motivo = "limite_da_classe" if classe in LIMITE_5_BITS else "R_max"
            break
    return {"classe": classe, "s_max": s_ok, "motivo": motivo}


def guarda_ram(info_ant, info_atual, limite_bytes, rss_atual):
    """True se o proximo estagio provavelmente estoura o limite: extrapola o RSS pelo crescimento de
    bytes_F do ultimo estagio. rss_atual pode ser None (entao so usa getsizeof de F, subestimado)."""
    if rss_atual is None:
        rss_atual = info_atual["bytes_F"]
    if info_ant is None or info_ant["bytes_F"] <= 0:
        return rss_atual > limite_bytes
    fator = max(1.0, info_atual["bytes_F"] / info_ant["bytes_F"])
    return rss_atual * fator > limite_bytes
