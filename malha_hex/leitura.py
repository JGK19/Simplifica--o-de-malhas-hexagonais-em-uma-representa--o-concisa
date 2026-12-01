"""
leitura.py -- camada unica de leitura/criacao para as classes de malha.

As classes de nuvem/ guardam o valor de F[ancora] de tres jeitos:
    dotted  F[c] = DOTTED({'t':..,'s':..})   -> F[c].t, F[c].s
    slots   F[c] = Face(t, s)                -> F[c].t, F[c].s
    byte    F[c] = (s << 3) | t  (int)       -> t = v & 7, s = v >> 3
    intkey  igual a byte, mas a CHAVE c e um int (coordenadas de rede em ponto fixo); floatkey: o mesmo inteiro como float;
    sorted  igual a intkey com F = SortedStore (busca binaria); fora da malha
            (snapshot, assinatura) a ancora e sempre decodificada para complex; a verificacao de corretude usa a VistaComplex
Este modulo e a UNICA fonte de verdade de como decodificar esse valor FORA da malha
(checker, equivalencia, contagens, relatorios). Dentro de uma regiao cronometrada as
operacoes usam os metodos da propria classe, nunca este modulo.

Funcoes:
    cria(nome, R, N, L=1.0, Lx=None, Ly=None, base=True)  -> malha (com basemesh() ja chamado)
    nome_de(mesh)                  -> 'dotted' | 'slots' | 'byte' | 'intkey'
    par(mesh, c)                   -> (t, s) da face de ancora c   (KeyError se nao existe)
    faces(mesh)                    -> gerador de (c, t, s), na ordem de iteracao de F
    snapshot(mesh)                 -> dict {c: (t, s)}  (copia independente)
    assinatura(mesh)               -> sha1 hex CANONICO (ordenado) de todas as faces
    assinatura_ordem(mesh)         -> sha1 hex na ORDEM de iteracao de F (ordem de insercao)
    hexagonos(mesh, smin=0)        -> lista de ancoras de hexagonos (t == 6) com s >= smin
    tipo_alvo(mesh, c)             -> 'h' (hexagono), 'b' (semi de BORDA: o mate A(c,s+1,t) nao esta em F) ou None
    alvos(mesh, smin=0)            -> ancoras que podem ser alvo de refine_rborder/simplify_rborder: hexagonos e semis de borda
    copia(mesh)                    -> nova malha da mesma classe com F copiado
"""
import copy
import hashlib
import struct

from malha_hex import nuvem as H

NOMES = ("dotted", "slots", "byte", "intkey", "floatkey", "sorted", "numba")


def cria(nome, R, N, L=1.0, Lx=None, Ly=None, base=True, classes=None, vista=True):
    """Cria uma malha da classe `nome`. `classes` permite injetar um registro alternativo
    (usado nos testes de mutacao); o padrao e nuvem.CLASSES.
    Classe de chave inteira (intkey): por padrao (vista=True) devolve a VistaComplex, que mostra a malha com ancoras
    complex como as outras classes; com vista=False devolve a malha NATIVA (chaves int; experimentos)."""
    reg = classes if classes is not None else H.CLASSES
    m = reg[nome](R, N, L, Lx, Ly)
    if base:
        m.basemesh()
    if vista and getattr(m, "CHAVE_INT", False):
        from malha_hex.nuvem.vista_inteira import VistaComplex
        return VistaComplex(m)
    return m


def chave_inteira(mesh):
    """True se as chaves de F da malha NATIVA sao int (HexMeshIntKey); a VistaComplex responde False."""
    return bool(getattr(mesh, "CHAVE_INT", False))


def _z(mesh, c):
    """ancora como complex, qualquer que seja a chave nativa"""
    return mesh.pos(c) if getattr(mesh, "CHAVE_INT", False) else c


def nome_de(mesh):
    """Classifica pelo TIPO DO VALOR de F (nao pela classe), para funcionar com subclasses."""
    n = getattr(mesh, "NOME", None)
    if n:
        return n
    if not mesh.F:
        raise ValueError("malha vazia: nao da para inferir a representacao")
    v = next(iter(mesh.F.values()))
    if isinstance(v, int):
        return "byte"
    if isinstance(v, dict):          # DOTTED e subclasse de dict; attrs de DOTTED usam dict.get, entao NAO usar hasattr(v, ...)
        return "dotted"
    if hasattr(type(v), "__slots__"):
        return "slots"
    raise TypeError(f"valor de F desconhecido: {type(v)!r}")


def par(mesh, c):
    v = mesh.F[c]
    if isinstance(v, int):
        return (v & 7, v >> 3)
    return (v.t, v.s)


def faces(mesh):
    for c, v in mesh.F.items():
        if isinstance(v, int):
            yield c, v & 7, v >> 3
        else:
            yield c, v.t, v.s


def snapshot(mesh):
    """{ancora COMPLEX: (t, s)}: igual para todas as classes (a chave inteira e decodificada aqui)."""
    return {_z(mesh, c): (t, s) for c, t, s in faces(mesh)}


def _pack(c, t, s):
    # "+ 0.0" troca -0.0 por +0.0 (os dois sao iguais como chave de dict, mas tem bytes diferentes)
    return struct.pack("<ddii", c.real + 0.0, c.imag + 0.0, t, s)


def assinatura(mesh):
    """sha1 das faces ordenadas por (re, im, t, s): igual para malhas iguais, qualquer ordem."""
    itens = sorted((z.real + 0.0, z.imag + 0.0, t, s) for z, t, s in ((_z(mesh, c), t, s) for c, t, s in faces(mesh)))
    h = hashlib.sha1()
    for re, im, t, s in itens:
        h.update(struct.pack("<ddii", re, im, t, s))
    return h.hexdigest()


def assinatura_ordem(mesh):
    """sha1 das faces na ordem de iteracao de F. Duas malhas construidas pela mesma
    sequencia de operacoes tem a mesma ordem; uma diferenca aqui sem diferenca em
    `assinatura` indica que a ORDEM de insercao divergiu (importa para o laco de LOD)."""
    h = hashlib.sha1()
    for c, t, s in faces(mesh):
        h.update(_pack(_z(mesh, c), t, s))
    return h.hexdigest()


def hexagonos(mesh, smin=0):
    return [c for c, t, s in faces(mesh) if t == 6 and s >= smin]


def tipo_alvo(mesh, c):
    """Classifica a face de ancora c como alvo de operacao (escopo do verificador, decisao do autor):
    'h' hexagono (t == 6) -> refine_rborder faz subdivide, simplify_rborder faz simplify;
    'b' semi de borda (t < 6 e o mate A(c, s+1, t) NAO esta em F) -> subdivide4 / simplify4
        (e o que o laco de LOD faz com semis avaliaveis);
    None: nao existe, ou e semi de INTERIOR (mate presente), que o LOD nao avalia diretamente."""
    v = mesh.F.get(c)
    if v is None:
        return None
    t, s = (v & 7, v >> 3) if isinstance(v, int) else (v.t, v.s)
    if t == 6:
        return "h"
    return "b" if mesh.A(c, s + 1, t) not in mesh.F else None


def alvos(mesh, smin=0):
    out = []
    for c, t, s in faces(mesh):
        if s >= smin and (t == 6 or mesh.A(c, s + 1, t) not in mesh.F):
            out.append(c)
    return out


def copia(mesh):
    """Copia estrutural: nova instancia da mesma classe, F copiado (valores mutaveis
    de dotted/slots sao copiados em profundidade, os inteiros de byte sao imutaveis)."""
    if hasattr(mesh, "copia_nativa"):
        return mesh.copia_nativa()
    novo = type(mesh)(mesh.R, mesh.N, mesh.L, mesh.Lx, mesh.Ly)
    if getattr(mesh, "CHAVE_INT", False):
        novo.F = mesh.F.copy()           # valores int imutaveis; vale para dict e SortedStore
    else:
        novo.F = {c: (v if isinstance(v, int) else copy.deepcopy(v)) for c, v in mesh.F.items()}
    return novo
