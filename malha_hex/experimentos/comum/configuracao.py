"""
configuracao.py -- parametros dos experimentos (um unico lugar; toda saida grava a Config usada).

Config e uma dataclass com valores padrao; `carrega(arquivo_json)` le, `grava(cfg, arquivo)` escreve,
`preset(nome, **kw)` devolve uma Config pronta:
    'niveis'      P1: cada estagio e uma passada global completa (max_ops=None); tamanhos ~x3,9 por estagio.
    'geometrico'  P2: tamanhos-alvo em progressao geometrica (alvos_N) entre n_min e n_max; o estagio
                  termina quando len(F) atinge o alvo (max_ops, se dado, limita ainda cada estagio).

Semantica de max_ops / alvos_N (ver crescimento.py):
    max_ops=None, alvos_N=None : estagio = uma passada global do nivel corrente (o maximo).
    max_ops=int,  alvos_N=None : estagio termina ao fazer max_ops splits OU ao terminar a passada.
    alvos_N=lista              : estagio i termina quando len(F) >= alvos_N[i] (a passada continua no
                                 nivel seguinte se acabar antes); max_ops, se dado, e um teto por estagio.
"""
import json
import math
from dataclasses import asdict, dataclass, field, fields


@dataclass
class Config:
    # --- malha ---------------------------------------------------------------
    classe: str = "byte"              # 'dotted' | 'slots' | 'byte' | 'intkey' | 'floatkey' | 'sorted' | 'numba'
    N_base: int = 2                   # tamanho da malha base (area 2*N^2)
    R: int = 16                       # profundidade permitida da classe (Byte guarda s em 5 bits: s <= 31)
    L: float = 1.0
    # --- crescimento -----------------------------------------------------------
    regime: str = "U"                 # 'U' uniforme | 'F' foco | 'M' misto (uniforme e depois foco)
    n_estagios: int = 10
    max_ops: int = None               # None = passada global completa
    alvos_N: list = None              # lista de tamanhos-alvo (P2)
    avanca_nivel: bool = False        # P3: cada estagio sobe UM nivel e para apos max_ops splits (nivel incompleto), depois balanceia
    balancear: bool = True            # balanceamento forcado ao fim de estagios parciais
    passadas_balanco: int = 4
    ordem_candidatos: str = "aleatoria"   # 'aleatoria' | 'espacial'
    kappa: float = 1.5                # foco: refina se dist*2^e < kappa
    foco_modo: str = "centro"         # 'centro' | 'borda'
    nivel_uniforme_antes_do_foco: int = 5   # regime M
    # --- medida ----------------------------------------------------------------
    m: int = 5                        # RODADAS medidas por estagio; cada rodada = 4 lotes (2 no alvo, 2 no controle)
    k: int = 100                      # pares (split+simplify) por lote
    aquecimento: int = 1              # RODADAS descartadas por estagio (E2/E3)
    gc_modo: str = "off"              # 'on' | 'off' dentro da regiao cronometrada
    estrato: str = "hex"              # 'hex' | 'borda' | 'ambos'
    nivel_controle: int = 4           # malha de controle de tamanho fixo (nivel uniforme)
    k_min_borda: int = 8
    k_acessos: int = 2000             # acessos por lote do baseline de dict puro
    # --- variantes (E3) --------------------------------------------------------
    variante_cache_fria: bool = False
    ablacao_lattice: bool = False
    ckpt_ops: int = 0                 # E1 memoria: checkpoint leve a cada ckpt_ops operacoes (serie temporal densa); 0 = so ao fim dos niveis
    rastreia_memoria: bool = True     # E1 memoria: liga o tracemalloc (5,7x mais lento); False = so bytes_malha exato, getsizeof e RSS
    log_dobrado: bool = False         # E1: log de tamanho dobrado (controle: o log nao afeta o tempo)
    buffer_cache_mb: int = 128        # buffer varrido para expulsar a cache (>= 4x L3 recomendado)
    # --- A/A do controle (aa_controle) ---------------------------------------
    aa_modo: str = "isolado"          # 'isolado' (so as duas malhas pequenas) | 'ao_lado' (a malha grande cresce no processo, sem ser medida)
    aa_N: list = None                 # rotulos de N dos estagios no modo isolado (None = os do piloto P3)
    # --- execucao --------------------------------------------------------------
    ordem: str = "subida"             # 'subida' | 'aleatoria' (um processo por estagio, ordem sorteada)
    estagio_unico: int = None         # usado com ordem='aleatoria': indice do estagio a medir
    modo: str = "tempo"               # 'tempo' | 'estrutural' | 'memoria' (E1) (contagem de ops de dict, sem cronometrar)
    exec_id: int = 0                  # identifica a execucao (agrupa arquivos da ordem aleatoria)
    n_exec: int = 1
    semente: int = 12345
    limite_ram_gb: float = 6.0
    saida: str = "resultados/campanha"
    tag: str = ""
    piloto: bool = False

    def valida(self):
        ok = lambda c, msg: (_ for _ in ()).throw(ValueError(msg)) if not c else None  # noqa: E731
        ok(self.classe in ("dotted", "slots", "byte", "intkey", "floatkey", "sorted", "numba"), f"classe invalida: {self.classe}")
        ok(self.regime in ("U", "F", "M"), f"regime invalido: {self.regime}")
        ok(self.ordem in ("subida", "aleatoria"), f"ordem invalida: {self.ordem}")
        ok(self.modo in ("tempo", "estrutural", "memoria"), f"modo invalido: {self.modo}")
        ok(self.estrato in ("hex", "borda", "ambos"), f"estrato invalido: {self.estrato}")
        ok(self.gc_modo in ("on", "off"), f"gc_modo invalido: {self.gc_modo}")
        ok(self.ordem_candidatos in ("aleatoria", "espacial"), "ordem_candidatos invalida")
        ok(self.foco_modo in ("centro", "borda"), "foco_modo invalido")
        ok(self.max_ops is None or self.max_ops >= 1, "max_ops deve ser None ou >= 1")
        ok(self.alvos_N is None or (len(self.alvos_N) >= 1 and all(
            b > a for a, b in zip(self.alvos_N, self.alvos_N[1:]))), "alvos_N deve ser crescente")
        ok(self.n_estagios >= 1, "n_estagios >= 1")
        if self.avanca_nivel:
            ok(self.regime == "U" and self.alvos_N is None, "avanca_nivel exige regime U e alvos_N None")
        ok(self.aa_modo in ("isolado", "ao_lado"), f"aa_modo invalido: {self.aa_modo}")
        ok(self.m >= 1 and self.k >= 1, "m e k >= 1")
        ok(self.R >= 1, "R >= 1")
        if self.classe in ("byte", "intkey", "floatkey", "sorted", "numba"):
            ok(self.R <= 31, "as classes byte, intkey, floatkey, sorted e numba guardam s em 5 bits: R <= 31")
        if self.ordem == "aleatoria":
            ok(self.estagio_unico is not None, "ordem='aleatoria' exige estagio_unico")
        return self

    @property
    def estagios_total(self):
        return len(self.alvos_N) if self.alvos_N else self.n_estagios


def alvos_geometricos(n_min, n_max, n):
    """n tamanhos em progressao geometrica de n_min a n_max (inclusive, arredondados)."""
    if n < 2:
        return [int(n_max)]
    r = (n_max / n_min) ** (1.0 / (n - 1))
    return [int(round(n_min * r ** i)) for i in range(n)]


def preset(nome, n_min=355, n_max=3_070_000, n=10, **kw):
    """P1 'niveis', P2 'geometrico' ou P3 'parcial' (avanca de nivel apos max_ops splits, com balanceamento). kw sobrescreve campos da Config."""
    if nome == "niveis":
        base = dict(regime="U", max_ops=None, alvos_N=None, n_estagios=n, balancear=False, tag="P1")
    elif nome == "geometrico":
        base = dict(regime="U", max_ops=None, alvos_N=alvos_geometricos(n_min, n_max, n), n_estagios=n,
                    balancear=True, tag="P2")
    elif nome == "parcial":
        base = dict(regime="U", max_ops=20000, alvos_N=None, avanca_nivel=True, n_estagios=n, balancear=True, tag="P3")
    else:
        raise ValueError(f"preset desconhecido: {nome}")
    base.update(kw)
    return Config(**base).valida()


def para_dict(cfg):
    return asdict(cfg)


def de_dict(d):
    nomes = {f.name for f in fields(Config)}
    desconhecidos = set(d) - nomes
    if desconhecidos:
        raise ValueError(f"campos desconhecidos na configuracao: {sorted(desconhecidos)}")
    return Config(**d).valida()


def grava(cfg, arquivo):
    with open(arquivo, "w", encoding="utf-8") as f:
        json.dump(para_dict(cfg), f, indent=1)


def carrega(arquivo):
    with open(arquivo, encoding="utf-8") as f:
        return de_dict(json.load(f))


def da_linha_de_comando(argv=None, descricao=""):
    """CLI comum: --config arquivo.json | --preset niveis|geometrico, mais sobrescritas --campo valor
    (valor em JSON: --max_ops 500, --alvos_N '[355,1000]', --classe slots). Devolve Config."""
    import argparse
    p = argparse.ArgumentParser(description=descricao)
    p.add_argument("--config", help="arquivo JSON de configuracao")
    p.add_argument("--preset", choices=["niveis", "geometrico", "parcial"])
    p.add_argument("--n_min", type=int, default=355)
    p.add_argument("--n_max", type=int, default=3_070_000)
    for f in fields(Config):
        p.add_argument("--" + f.name, default=None)
    a = p.parse_args(argv)
    if a.config:
        cfg = carrega(a.config)
    elif a.preset:
        cfg = preset(a.preset, n_min=a.n_min, n_max=a.n_max, n=Config.n_estagios)
    else:
        cfg = Config()
    d = para_dict(cfg)
    for f in fields(Config):
        v = getattr(a, f.name)
        if v is not None:
            try:
                d[f.name] = json.loads(v)
            except json.JSONDecodeError:
                d[f.name] = v
    return de_dict(d)


def bytes_do_limite(cfg):
    return int(cfg.limite_ram_gb * (1 << 30))


def razao_geometrica(alvos):
    return [b / a for a, b in zip(alvos, alvos[1:])]


if __name__ == "__main__":
    print(json.dumps(para_dict(da_linha_de_comando()), indent=1))
