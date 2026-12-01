"""
sessao.py -- uma malha + contador S05 + oraculo + contabilidade.

Sessao(mesh, ref, checker) :
    .refina(c)            refine_rborder(c)
    .tenta_simplify(c)    consulta o oraculo ANTES, chama simplify_rborder(c), compara, registra
    .verifica_malha()     verificador_geometrico.verifica(mesh, ref) (completo); acumula violacoes
    .contagens            Counter de eventos; .matriz  Counter[(camada, tipo, deveria, aceitou)]
    .causas               Counter[(tipo, causa)] das recusas; .exemplos  casos raros (lista limitada)

Camadas da matriz (cada uma com sua definicao de "deveria aceitar"):
    'G'   G_inv                      (so geometria: o merge e o inverso exato de um split)
    'GC'  G_inv e C                  (a decisao do oraculo para a classe: geometria e contador de splits de S05;
                                      a camada principal e a que compara a verificacao de rede com o contador)
Celulas: (deveria, aceitou) = (1,1) acerto aceito; (0,0) acerto recusado; (1,0) INCOMPLETUDE;
(0,1) FALHA DE SEGURANCA (a classe aceitou o que nao devia).
Em GC, (1,0) = a verificacao de rede recusa onde o contador permitiria e (0,1) = a verificacao de rede
aceita onde o contador recusaria: as duas medem a EQUIVALENCIA verificacao de rede x contador.
Outros contadores: resultado_diferente (classe aceitou mas o estado final difere do merge do oraculo),
excecoes, incoerencia (G_inv x estrutural x G_val), geo_ok_contador_recusa (G_inv verdadeiro mas o contador
recusa: o merge seria geometricamente valido e a politica o recusa).
Com checker=True: merge_incond_quebra_malha (verificador_geometrico rejeita o estado hipotetico) e
merge_incond_valido_mas_nao_inverso (verificador_geometrico aceita, mas subdividir de novo nao reproduz o estado).
"""
from collections import Counter

from malha_hex.corretude import verificador_geometrico
from malha_hex import leitura
from malha_hex.corretude import oraculo
from malha_hex.corretude import contador_sussner as CS


class Sessao:
    def __init__(self, mesh, ref=None, checker=False, max_exemplos=8):
        self.mesh = mesh
        self.ref = ref if ref is not None else verificador_geometrico.referencia(mesh)
        self.checker = checker
        self.ctr = CS.ContadorS05(mesh)
        self.matriz = Counter()
        self.causas = Counter()
        self.contagens = Counter()
        self.exemplos = {}
        self.max_exemplos = max_exemplos
        self.violacoes_checker = []

    def _exemplo(self, chave, info):
        lst = self.exemplos.setdefault(chave, [])
        if len(lst) < self.max_exemplos:
            lst.append(info)

    def refina(self, c):
        try:
            self.mesh.refine_rborder(c)
            self.contagens["refines"] += 1
            return True
        except Exception as e:  # noqa: BLE001
            self.contagens["excecoes_refine"] += 1
            self._exemplo("excecao_refine", (c, repr(e)))
            return False

    def tenta_simplify(self, c):
        q = oraculo.consulta(self.mesh, c, self.ctr, self.ref, checker=self.checker)
        if q is None:
            self.contagens["alvo_invalido"] += 1
            return None
        antes = {a: leitura.par(self.mesh, a) for a in q["esperado"] if a in self.mesh.F}
        try:
            r = self.mesh.simplify_rborder(c)
        except Exception as e:  # noqa: BLE001
            self.contagens["excecoes_simplify"] += 1
            self._exemplo("excecao_simplify", (c, repr(e)))
            return None
        aceitou = r is True
        tipo = q["tipo"]
        self.contagens["consultas"] += 1
        if q["incoerencia"]:
            self.contagens["incoerencia"] += 1
            self._exemplo("incoerencia", (c, tipo, q["invertivel"], q["valida"]))
        if q["invertivel"] and q["C"] is False:
            self.contagens["geo_ok_contador_recusa"] += 1
        if q["valida"] is not None:                      # so com checker=True
            if not q["valida"]:
                self.contagens["merge_incond_quebra_malha"] += 1
            elif not q["invertivel"]:
                self.contagens["merge_incond_valido_mas_nao_inverso"] += 1
        camadas = [("G", q["invertivel"]), ("GC", q["deveria"])]
        for nome, dev in camadas:
            self.matriz[(nome, tipo, int(bool(dev)), int(aceitou))] += 1
        if q["deveria"] != aceitou:
            self._exemplo("divergencia_GC", (c, tipo, q["deveria"], aceitou, q["causa"], antes))
        if not aceitou:
            self.causas[(tipo, q["causa"] if q["causa"] else "RECUSOU_QUE_DEVERIA")] += 1
        else:
            depois = {a: leitura.par(self.mesh, a) for a in q["esperado"] if a in self.mesh.F}
            esperado = {a: v for a, v in q["esperado"].items()}
            vivos_esp = {a for a in antes if a not in esperado}      # apagados pelo merge
            if depois != esperado or any(a in self.mesh.F for a in vivos_esp):
                self.contagens["resultado_diferente"] += 1
                self._exemplo("resultado_diferente", (c, tipo, esperado, depois))
        return aceitou

    def verifica_malha(self):
        r = verificador_geometrico.verifica(self.mesh, self.ref)
        self.contagens["verificacoes_checker"] += 1
        if not r.ok:
            self.contagens["violacoes_checker"] += 1
            if len(self.violacoes_checker) < 5:
                self.violacoes_checker.append(r.erros[:3])
        return r.ok

    def resumo(self):
        out = {"contagens": dict(self.contagens), "matriz": {}, "causas": {}, "exemplos": self.exemplos,
               "violacoes_checker": self.violacoes_checker, "sem_registro": self.ctr.sem_registro}
        for (cam, tipo, dev, ac), n in sorted(self.matriz.items()):
            out["matriz"][f"{cam}/{tipo}/deveria={dev}/aceitou={ac}"] = n
        for (tipo, causa), n in sorted(self.causas.items()):
            out["causas"][f"{tipo}/{causa}"] = n
        return out


def soma_resumos(rs):
    """soma resumos de varias sessoes (so contadores; exemplos ficam os primeiros)"""
    tot = {"contagens": Counter(), "matriz": Counter(), "causas": Counter(), "exemplos": {}, "sem_registro": 0,
           "violacoes_checker": []}
    for r in rs:
        for k in ("contagens", "matriz", "causas"):
            tot[k].update(r[k])
        tot["sem_registro"] += r["sem_registro"]
        for k, v in r["exemplos"].items():
            tot["exemplos"].setdefault(k, [])
            tot["exemplos"][k] += v[: max(0, 5 - len(tot["exemplos"][k]))]
        tot["violacoes_checker"] += r["violacoes_checker"][: max(0, 5 - len(tot["violacoes_checker"]))]
    return {k: (dict(v) if isinstance(v, Counter) else v) for k, v in tot.items()}
