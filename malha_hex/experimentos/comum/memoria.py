"""
memoria.py -- RSS, tracemalloc e tamanho do log.
rss_bytes()          RSS do processo: Linux /proc/self/status (VmRSS); Windows ctypes GetProcessMemoryInfo;
                     senao None.
rastreia_inicia/atual/pico/reseta_pico/para    wrappers de tracemalloc
tamanho_log(log)     bytes exatos do log (array('d')): len*itemsize (+ overhead do objeto)
bytes_dict_total(F)  sys.getsizeof(F) + (se valores nao-int) getsizeof dos valores
"""
import sys
import tracemalloc


_WIN = {}   # cache da maquinaria ctypes (Windows): criada uma vez, para nao alocar a cada leitura


def _prepara_windows():
    import ctypes
    from ctypes import wintypes

    class PMC(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.GetCurrentProcess.restype = wintypes.HANDLE
    k32.GetCurrentProcess.argtypes = []
    # GetProcessMemoryInfo vive em kernel32 (K32GetProcessMemoryInfo) e em psapi; sem argtypes o handle
    # pseudo (-1) e truncado em 32 bits e a chamada falha em Python de 64 bits.
    try:
        fn = k32.K32GetProcessMemoryInfo
    except AttributeError:
        fn = ctypes.WinDLL("psapi", use_last_error=True).GetProcessMemoryInfo
    fn.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
    fn.restype = wintypes.BOOL
    _WIN.update(ctypes=ctypes, PMC=PMC, fn=fn, proc=k32.GetCurrentProcess(), pmc=PMC())
    _WIN["pmc"].cb = ctypes.sizeof(PMC)


def rss_bytes():
    """RSS do processo. Linux: /proc; Windows: ctypes (maquinaria criada na 1a chamada e reutilizada;
    chame uma vez ANTES de ligar o tracemalloc para que a 1a chamada nao entre na contagem)."""
    try:
        with open("/proc/self/status") as f:
            for ln in f:
                if ln.startswith("VmRSS:"):
                    return int(ln.split()[1]) * 1024
    except OSError:
        pass
    try:
        if not _WIN:
            _prepara_windows()
        if _WIN["fn"](_WIN["proc"], _WIN["ctypes"].byref(_WIN["pmc"]), _WIN["pmc"].cb):
            return int(_WIN["pmc"].WorkingSetSize)
    except Exception:
        pass
    return None


def rastreia_inicia():
    if not tracemalloc.is_tracing():
        tracemalloc.start()


def rastreia_atual():
    return tracemalloc.get_traced_memory()[0]


def rastreia_pico():
    return tracemalloc.get_traced_memory()[1]


def rastreia_reseta_pico():
    tracemalloc.reset_peak()


def rastreando():
    return tracemalloc.is_tracing()


def rastreia_para():
    if tracemalloc.is_tracing():
        tracemalloc.stop()


def tamanho_log(log):
    return sys.getsizeof(log)


def _bytes_valor(v):
    """Bytes alocados POR um valor de F alem do ponteiro do dict (ints pequenos, -5..256, sao compartilhados: 0)."""
    if isinstance(v, int):
        return 0 if -5 <= v <= 256 else sys.getsizeof(v)
    t = sys.getsizeof(v)
    if isinstance(v, dict):
        for x in v.values():
            t += _bytes_valor(x)
    elif hasattr(v, "__slots__"):
        for nome in v.__slots__:
            if hasattr(v, nome):
                t += _bytes_valor(getattr(v, nome))
    return t


def bytes_malha(F):
    """Memoria EXATA da malha: tabela do dict + objeto-chave (complex) de cada face + objeto-valor.
    Independe do tracemalloc (nao inclui log, candidatos nem nada do experimento)."""
    if hasattr(F, "bytes_total"):      # SortedStore: arrays compactos, sem objeto por face
        return F.bytes_total()
    t = sys.getsizeof(F)
    gs = sys.getsizeof
    for k, v in F.items():
        t += gs(k) + _bytes_valor(v)
    return t


def bytes_dict_total(F):
    t = sys.getsizeof(F)
    for v in F.values():
        if not isinstance(v, int):
            t += sys.getsizeof(v)
            if isinstance(v, dict):
                pass
        break
    return t
