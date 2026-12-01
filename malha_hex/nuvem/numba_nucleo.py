"""
numba_nucleo.py -- nucleo numba ENXUTO da cloud (tabela hash de enderecamento aberto em um unico array int64).

Derivado de lod_hex20/hexnb.py (tabela, hash fmix64, sondagem linear, remocao com deslocamento para tras), mas SO com o que as
classes de nuvem/ fazem: nao ha tabela dirty, log de mudancas, buffer de faces novas, criterio nem balanceamento. Cada funcao
recebe so tres arrays: (tab, par, OFF).

    tab  int64[cap]       slot = (chave << 8) | valor   (valor = (s << 3) | t, o mesmo de HexMeshByte/IntKey; EMPTY = -2^63)
    par  int64[8]         0 R | 1 FB | 2 W | 3 nfaces | 4 limite de faces (2/3 da capacidade) | 5 estouro
    OFF  int64[FB+1, 6]   OFF[s][k]: delta de chave de A(c, s, k) = c + OFF[s][k]   (a tabela de HexMeshIntKey)

Crescimento: as funcoes "de topo" (t_*, refine_rborder) devolvem 1 SEM ALTERAR NADA se nfaces + MARGEM > limite; o chamador (Python)
dobra a tabela (rehash) e repete. MARGEM cobre o maior numero de faces novas de uma operacao de topo.
Semantica identica a de HexMeshByte (nuvem/): mesmas decisoes de recusa, mesma ordem de escrita.
"""
import numpy as np
from numba import njit

EMPTY = np.int64(-9223372036854775808)
MARGEM = 64
P_R, P_FB, P_W, P_N, P_LIM, P_OVF, P_ABL = 0, 1, 2, 3, 4, 5, 6   # P_ABL: ablacao da regra de rede (1 = on_lattice sempre True)


@njit(cache=True, inline='always')
def _hh(k, mask):
    x = np.uint64(k)                       # fmix64 (MurmurHash3)
    x ^= x >> np.uint64(33)
    x *= np.uint64(0xFF51AFD7ED558CCD)
    x ^= x >> np.uint64(33)
    x *= np.uint64(0xC4CEB9FE1A85EC53)
    x ^= x >> np.uint64(33)
    return np.int64(x & mask)


@njit(cache=True)
def tget(tab, key):
    mask = np.uint64(tab.shape[0] - 1)
    i = _hh(key, mask)
    while True:
        s = tab[i]
        if s == EMPTY:
            return np.int64(-1)
        if (s >> 8) == key:
            return s & 255
        i = (i + 1) & np.int64(mask)


@njit(cache=True)
def tput(tab, key, val):
    """insere ou atualiza; devolve 1 se criou."""
    mask = np.uint64(tab.shape[0] - 1)
    i = _hh(key, mask)
    while True:
        s = tab[i]
        if s == EMPTY:
            tab[i] = (key << 8) | val
            return 1
        if (s >> 8) == key:
            tab[i] = (key << 8) | val
            return 0
        i = (i + 1) & np.int64(mask)


@njit(cache=True)
def tdel(tab, key):
    """remove (deslocamento para tras); devolve 1 se existia."""
    mask = np.uint64(tab.shape[0] - 1)
    imask = np.int64(mask)
    i = _hh(key, mask)
    while True:
        s = tab[i]
        if s == EMPTY:
            return 0
        if (s >> 8) == key:
            break
        i = (i + 1) & imask
    j = i
    while True:
        j = (j + 1) & imask
        if tab[j] == EMPTY:
            break
        k = _hh(tab[j] >> 8, mask)
        if i <= j:
            dentro = (i < k) and (k <= j)
        else:
            dentro = (i < k) or (k <= j)
        if dentro:
            continue
        tab[i] = tab[j]
        i = j
    tab[i] = EMPTY
    return 1


@njit(cache=True)
def rehash(old, new):
    """reinsere todas as faces de `old` em `new` (mais larga, vazia)"""
    for i in range(old.shape[0]):
        s = old[i]
        if s != EMPTY:
            tput(new, s >> 8, s & 255)


# --------------------------------------------------------------------------- escrita (funil) --------------
@njit(cache=True)
def put(tab, par, c, v):
    """F[c] = v. Protecao: tabela cheia (nao deveria ocorrer com MARGEM) marca par[5] e nao escreve."""
    if par[3] + 1 >= tab.shape[0]:
        par[5] = 1
        return
    if tput(tab, c, v):
        par[3] += 1


@njit(cache=True)
def delete(tab, par, c):
    if tdel(tab, c):
        par[3] -= 1


@njit(cache=True)
def addface(tab, par, c, t, s):
    v = tget(tab, c)
    if v >= 0:
        put(tab, par, c, (((v >> 3) + 1) << 3) | 6)      # set_ts(c, 6, get_s(c) + 1)
    else:
        put(tab, par, c, (s << 3) | t)


# --------------------------------------------------------------------------- subdivisao -------------------
@njit(cache=True)
def _subdivide(tab, par, OFF, c):
    v = tget(tab, c)
    s = v >> 3
    for k in range(6):
        addface(tab, par, c + OFF[s + 1, k], k, s)
    put(tab, par, c, ((s + 1) << 3) | (v & 7))


@njit(cache=True)
def _subdivide4(tab, par, OFF, c):
    v = tget(tab, c)
    t = v & 7
    s = v >> 3
    for j in range(2, 5):
        k = (t + j) % 6
        addface(tab, par, c + OFF[s + 2, k], k, s + 1)
    put(tab, par, c, ((s + 1) << 3) | t)


@njit(cache=True)
def _refine(tab, par, OFF, c):
    v = tget(tab, c)
    if (v & 7) == 6:
        _subdivide(tab, par, OFF, c)
    else:
        s = v >> 3
        m = c + OFF[s + 1, v & 7]
        if tget(tab, m) < 0:
            _subdivide4(tab, par, OFF, c)
        else:
            _refine(tab, par, OFF, m)
            _refine(tab, par, OFF, c)


@njit(cache=True)
def _cheio(par):
    return par[3] + MARGEM > par[4]


@njit(cache=True)
def refine_rborder(tab, par, OFF, c):
    """refine_rborder de HexMeshByte. Devolve 1 (sem alterar nada) se a tabela precisa crescer; 2 se a tabela estourou; 0 se refinou."""
    if _cheio(par):
        return 1
    _refine(tab, par, OFF, c)
    return 2 if par[5] else 0


@njit(cache=True)
def t_subdivide(tab, par, OFF, c):
    if _cheio(par):
        return 1
    _subdivide(tab, par, OFF, c)
    return 0


@njit(cache=True)
def t_subdivide4(tab, par, OFF, c):
    if _cheio(par):
        return 1
    _subdivide4(tab, par, OFF, c)
    return 0


@njit(cache=True)
def t_put(tab, par, c, v):
    if par[3] + 1 > par[4]:
        return 1
    put(tab, par, c, v)
    return 0


# --------------------------------------------------------------------------- simplificacao ---------------
@njit(cache=True)
def on_lattice(par, c, s):
    if par[6] != 0:           # ablacao (sondas.ablacao): a checagem da rede e desligada
        return True
    j = par[1] - s
    if j <= 0:
        return True
    m = (np.int64(1) << j) - 1
    return (c & m) == 0 and ((c >> par[2]) & m) == 0


@njit(cache=True)
def _simplify(tab, par, OFF, c, v):
    """simplify de HexMeshByte para hexagono c de valor v. True se simplificou."""
    s = v >> 3
    if s < 1 or not on_lattice(par, c, s - 1):
        return False
    mask = 0                                  # bit k: a vizinha k e o semi (apagar); senao e hexagono (vira semi (k+3)%6)
    for k in range(6):
        fh = tget(tab, c + OFF[s, k])
        if fh < 0:
            return False
        ht = fh & 7
        hs = fh >> 3
        if ht == k:
            if hs != s - 1:
                return False
            mask |= 1 << k
        elif ht == 6:
            if hs != s:
                return False
        else:
            return False
    for k in range(6):
        h = c + OFF[s, k]
        if (mask >> k) & 1:
            delete(tab, par, h)
        else:
            put(tab, par, h, ((s - 1) << 3) | ((k + 3) % 6))
    put(tab, par, c, ((s - 1) << 3) | 6)
    return True


@njit(cache=True)
def _simplify4(tab, par, OFF, c, v):
    """simplify4 de HexMeshByte para semi de borda c (sem mate). True se simplificou."""
    t = v & 7
    s = v >> 3
    if tget(tab, c + OFF[s + 1, t]) >= 0 or not on_lattice(par, c, s):
        return False
    mask = 0
    for j in range(2, 5):
        k = (t + j) % 6
        fh = tget(tab, c + OFF[s + 1, k])
        if fh < 0:
            return False
        ht = fh & 7
        hs = fh >> 3
        if ht == k and hs == s:
            mask |= 1 << k
        elif ht == 6 and hs == s + 1:
            pass
        else:
            return False
    for j in range(2, 5):
        k = (t + j) % 6
        h = c + OFF[s + 1, k]
        if (mask >> k) & 1:
            delete(tab, par, h)
        else:
            hs = tget(tab, h) >> 3
            put(tab, par, h, ((hs - 1) << 3) | ((k + 3) % 6))
    put(tab, par, c, ((s - 1) << 3) | t)
    return True


@njit(cache=True)
def simplify_rborder(tab, par, OFF, c):
    """simplify_rborder de HexMeshByte (despacho por tipo). Ancora ausente: False."""
    v = tget(tab, c)
    if v < 0:
        return False
    if (v & 7) == 6:
        return _simplify(tab, par, OFF, c, v)
    return _simplify4(tab, par, OFF, c, v)


@njit(cache=True)
def t_simplify(tab, par, OFF, c):
    v = tget(tab, c)
    if v < 0 or (v & 7) != 6:
        return False
    return _simplify(tab, par, OFF, c, v)


@njit(cache=True)
def t_simplify4(tab, par, OFF, c):
    v = tget(tab, c)
    if v < 0 or (v & 7) == 6:
        return False
    return _simplify4(tab, par, OFF, c, v)
