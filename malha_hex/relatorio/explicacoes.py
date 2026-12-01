"""Texto de explicacao de cada tabela e figura: de que experimento vem, o que e cada coluna, como ler.
Texto fixo; nao contem resultados (os numeros vem sempre dos dados)."""

NXC = ("**Estágio**: ordem do estágio de crescimento da malha. **N**: número médio de faces da malha nesse estágio (média entre classes e execuções). "
       "Uma coluna por implementação.")
CEL_MDP = "Cada célula é a média entre as execuções, com o desvio-padrão entre parênteses."
CEL_MEDIA = "Cada célula é um único número, calculado a partir das médias."
TESTE = ("**Classe** e **Operação**: a combinação testada. **β̄**: média, entre as execuções, da inclinação de ln Y contra ln N (Y = tempo do alvo / tempo do controle). "
         "Se o custo fosse constante, β seria zero. **U**: limite superior unilateral de 95% para β (distribuição t). **Cresc. (%)**: o maior crescimento do custo, de N̄mín a N̄máx, compatível com U, "
         "(N̄máx/N̄mín)^U − 1. **ρ̄**: correlação de postos de Spearman entre Y e N, média das execuções. **p_assoc**: p da ausência de associação, por permutação. "
         "**p_tol**: p do teste de que β está abaixo da margem δ, com correção de Holm entre split e simplify. **Leitura**: *constante* (sem associação detectável e dentro da tolerância), "
         "*dentro da tolerância* (há associação, mas o limite superior fica abaixo da margem), *não* (não se pode afirmar tolerância).")

E = {
    "A1": dict(exp="Medição de objetos (`sys.getsizeof`) feita ao gerar o relatório, mais a memória total da malha medida no ciclo E1 (execução de memória).",
               col="**Chave** e **Valor**: tipo do objeto e, entre parênteses, os bytes que ele ocupa por face. **Total por face**: memória da malha inteira dividida por N, incluindo a tabela do dicionário ou os vetores.",
               ler="A soma de chave e valor não é o total: a tabela do dicionário (índice e entradas) também ocupa memória por face."),
    "A2": dict(exp="Configuração gravada em cada arquivo da campanha e contagem dos arquivos.", col="**Parâmetro**: o que foi configurado. **Valor**: o valor usado. **Origem**: de onde o relatório o leu.",
               ler="Estes são os valores efetivos desta campanha; o texto do artigo os justifica."),
    "A3": dict(exp="Verificação de corretude (experimentos A a D): cada implementação foi comparada, consulta a consulta, com um oráculo.",
               col="**Alvo**: o que se tenta fundir (hexágono ou semi-hexágono de borda). **Oráculo**: o que o oráculo decide (aceita ou recusa). **Classe aceita / recusa**: quantas vezes a implementação aceitou ou recusou.",
               ler="A diagonal são os acordos. Fora dela, 'oráculo recusa e classe aceita' é falha de segurança; 'oráculo aceita e classe recusa' é incompletude."),
    "A5": dict(exp="E2 (tempo contra tamanho), tempo padrão.", col="**menor N / maior N**: tempo médio por operação (µs) no primeiro e no último estágio. **razão**: maior N sobre menor N.",
               ler="Uma razão próxima de 1 indica custo quase independente do tamanho."),
    "A7": dict(exp="E2, tempo padrão (média dos regimes frio e quente), controle no nível 4, ε = 20%.", col=TESTE, ler="Leia linha a linha; a tolerância é a margem δ do teste (Seção 6.4)."),
    "A9": dict(exp="E2, tempo padrão.", col="**L\\***: maior tamanho (em faces) até o qual o custo permanece dentro da tolerância em relação ao estágio de 43 faces; '(todos)' = todos os estágios aceitos. **1ª e 2ª mud.**: tamanho do primeiro estágio de cada novo trecho de nível constante de Y; **Salto**: variação do nível médio de Y em relação ao trecho anterior.",
               ler="L* diz até onde vale a tolerância; as mudanças mostram onde o custo salta."),
    "A10": dict(exp="E1 (ciclo completo: subida e descida), execução de memória.", col="**N** e **MB**: faces e megabytes da malha no maior tamanho (fim da subida) e ao fim da descida.", ler="A memória ao fim da descida mostra o que o interpretador não devolveu."),
    "A13": dict(exp="E3 (simplify/split e sem/com Λ), E1 e E2 (descida/frio).", col="**simplify/split**: tempo do simplify sobre o do split, mesma malha. **descida/frio**: simplify da descida do ciclo sobre o simplify a frio do E2. **sem/com Λ**: simplify com a regra de rede trocada por um predicado verdadeiro, sobre o simplify normal.", ler="Cada razão é um quociente de médias; 1 = custos iguais."),
    "E-4a": dict(exp="Corretude G: enumeração exaustiva dos estados alcançáveis da menor malha.", col="**Estados alcançáveis**: malhas distintas visitadas. **Consultas ao simplify**: quantas fusões foram consultadas. **Divergências**: falhas de segurança mais incompletudes contra o oráculo. **Geometricamente válidos recusados pela regra**: fusões válidas pela geometria que a regra de rede (como o contador) recusa.",
                 ler="As linhas com 'Enumeração completa? não' são malhas maiores, enumeradas até o limite de estados."),
    "E-4b": dict(exp="Corretude F: aplicar simplify até o ponto fixo em 60 execuções por família de estados, com a regra e com a regra substituída por um predicado verdadeiro.", col="**Com a regra** / **Sem a regra**: execuções que restituíram a malha base.", ler="A regra é necessária se, sem ela, nem todas as execuções voltam à base."),
    "E-4c": dict(exp="Aritmética (sem medição).", col="**Quantidade**: o que se calcula. **Valor**: o resultado.", ler="Contas sobre as larguras da representação; o leitor pode refazê-las."),
    "E-4d": dict(exp="E1 (ciclo), execução de memória: memória total da malha (`bytes_malha`) dividida por N em cada fim de estágio da subida.", col=NXC, ler=CEL_MEDIA + " A linha de ≈491 mil faces é a que dá a coluna 'Total por face' da Tabela 1."),
    "E-4e": dict(exp="E1 (ciclo), execução de memória da Numba: tabela de endereçamento aberto no fim de cada estágio da subida.", col="**Posições**: tamanho da tabela. **Bytes da tabela por face**: 8 × posições / N. **Fator de carga**: ocupação / posições.", ler="Uma execução de memória; é a fonte dos dados de memória (o E2 só mede tempo)."),
    "E-4f": dict(exp="Aritmética (sem medição).", col="**R**: profundidade máxima. **Bits da chave**: 2R + 2e_b + 9. As demais colunas dizem se a chave cabe no limite de cada implementação.", ler="O limite de cada implementação é a largura do tipo que guarda a chave."),
    "E-6.2a": dict(exp="E2, todas as classes e execuções.", col="**N médio / mínimo / máximo**: tamanho da malha no estágio, entre todas as execuções e classes. **Variação (%)**: (máximo − mínimo)/média.", ler="A última linha dá a razão entre o maior e o menor N médios, usada no cálculo da margem δ."),
    "E-6.2b": dict(exp="E2 (uma classe de referência; a construção da malha é a mesma nas demais).", col="**Nível**: nível de refino alcançado. **Operações feitas**: splits executados no estágio (limite de 20.000). **Forçadas (%)**: parcela dos splits impostos pelo balanceamento. **Profundidade média / máxima**: escala das faces.", ler="Operações abaixo do limite indicam nível concluído; no limite, nível incompleto."),
    "E-6.2c": dict(exp="Aritmética sobre os estágios de nível concluído de E-6.2a.", col="**Faces (N)**: tamanho da malha com o nível concluído. A razão é a de níveis consecutivos.", ler="O nível 12 completo é extrapolado com a razão, não medido."),
    "E-6.3b": dict(exp="Ambiente gravado pela campanha.", col="**Campo / Valor**: informação registrada.", ler="Informação que a campanha não grava (como o tamanho da cache L3) não aparece."),
    "E-6.4a": dict(exp="E2: razão Y entre o tempo da malha-alvo e o da malha de controle (nível 4), no mesmo lote.", col=NXC, ler=CEL_MDP + " Y plano ao longo de N indica custo constante."),
    "E-6.4b": dict(exp="E2 e ε = 20%.", col="**δ = ln(1+ε)/ln(N̄máx/N̄mín)**: a maior inclinação de ln Y contra ln N que ainda cabe na tolerância ε.", ler="δ é a margem do teste de tolerância."),
    "E-6.5a": dict(exp="A/A: o controle contra ele mesmo, 30 execuções por classe.", col="**β̄ / dp / mínimo / máximo**: inclinação de ln Y contra ln N em cada execução, resumida por célula.", ler="Sem efeito do tamanho, β deve oscilar em torno de zero."),
    "E-6.5b": dict(exp="A/A.", col="**W**: estatística de Shapiro–Wilk sobre os 30 β. **p** e **p (Holm)**: sem e com correção para as 14 células.", ler="Rejeitar normalidade é p pequeno; o teste t do artigo supõe β aproximadamente normal."),
    "E-6.5c": dict(exp="A/A.", col="**ρ̄**: Spearman médio entre Y e N. **p conjunto** e **p (Holm)**: teste de associação. **|ρ̄| por execução**: valor absoluto do ρ̄ médio da célula. A última linha traz a calibração.", ler="Sob permutabilidade, o desvio-padrão de ρ entre execuções é próximo de 1/√(n−1)."),
    "E-6.5d": dict(exp="A/A: reamostragem de 8 das 30 execuções (o número de execuções do E2).", col="**|ρ̄| observado**: associação média da célula. **Falso positivo (%)**: fração das reamostragens em que o teste de associação rejeitou, quando nada deveria haver.", ler="O nominal é 5%."),
    "E-6.5e": dict(exp="A/A: reamostragens de 8 execuções.", col="**δ mínimo / ε mínimo**: menor margem com que o teste aprova o controle. **Aprovação com ε = 20%**: fração das reamostragens aprovadas. **20% / ε mínimo**: folga entre ε escolhido e o piso.", ler="O ε escolhido deve estar bem acima do piso do ruído."),
    "E-6.5f": dict(exp="Aritmética com N do A/A.", col="**Quantidade / Valor**.", ler="Compara o crescimento tolerado se a tolerância fosse proporcional a ln N, em vez de a ln(1+ε)."),
    "E-6.5g": dict(exp="A/A: Y de cada execução.", col=NXC, ler=CEL_MDP),
    "E-7.1a": dict(exp="Corretude A a D (fuzz comum, refino parcial, em foco e uniforme).", col="**Execuções**: execuções do tipo. **Consultas**: fusões consultadas. **Recusadas pelo oráculo**: consultas em que o oráculo recusa. **Falhas de segurança / Incompletudes / Resultado diferente**: divergências contra o oráculo.", ler="Todas as colunas de divergência devem ser zero para a implementação concordar com o oráculo."),
    "E-7.1b": dict(exp="Corretude A a D.", col="**Verificações / Violações**: chamadas ao verificador global e violações achadas. **Execuções que voltaram à base**: o desfazer devolveu a malha inicial. **Fusões geometricamente válidas recusadas**: a geometria permitia e a regra/contador recusou (camada G).", ler="'—' no fuzz comum: esse tipo não tem etapa de desfazer."),
    "E-7.1e": dict(exp="Corretude D (refino uniforme).", col="**Consultas / Recusadas / Refinos / Fusões aceitas**: contagens por classe. **Soma das faces finais**: tamanho da malha final somado entre as execuções.", ler="Classes com a mesma sequência de operações devem ter as mesmas contagens."),
    "E-7.2a": dict(exp="E2, tempo padrão do alvo.", col=NXC, ler="Valores em µs por operação. " + CEL_MDP),
    "E-7.2c1": dict(exp="Razões das médias de E-7.2a/b.", col=NXC, ler="Tempo no estágio sobre o tempo com 43 faces. " + CEL_MEDIA),
    "E-7.2c2": dict(exp="Razões das médias de E-7.2a/b.", col=NXC, ler="Tempo no estágio sobre o do estágio anterior. " + CEL_MEDIA),
    "E-7.2d": dict(exp="Máximo das médias de E-7.2a/b.", col="**N do máximo**: tamanho do estágio em que o tempo médio é máximo. **µs**: esse tempo.", ler="Máximo antes do último estágio indica queda do custo no fim."),
    "E-7.2e": dict(exp="Ordem das médias de E-7.2a/b.", col=NXC.replace("Uma coluna por implementação.", "Cada coluna dá o posto da implementação."), ler="Posto 1 é a mais rápida."),
    "E-7.2e2": dict(exp="Comparação das médias com a Sorted.", col="**split / simplify**: primeiro N em que a classe fica mais lenta que a Sorted ('nunca' se isso não ocorre).", ler="A Sorted é a referência por não usar hash."),
    "E-7.2f": dict(exp="E2, regimes de cache: frio = primeiro acesso após expulsar a cache; quente = segundo acesso.", col=NXC, ler="Valores em µs. " + CEL_MDP),
    "E-7.2g": dict(exp="E2 estrutural: contagem de acessos ao dicionário (uma execução por classe).", col=NXC, ler="Máximo, entre as chamadas medidas, de acessos de uma só chamada."),
    "E-7.2h1": dict(exp="E2, execuções de tempo.", col=NXC, ler="Posições da tabela do dicionário; negrito = a tabela cresceu em relação ao estágio anterior."),
    "E-7.2h2": dict(exp="E2, execuções de tempo.", col=NXC, ler="Fator de carga = faces / posições. " + CEL_MDP),
    "E-7.3a": dict(exp="E2, uma inclinação por execução.", col="**β_1 … β_8**: inclinação de ln Y contra ln N em cada execução. **β̄ / dp**: média e desvio entre execuções. **U / Cresc. / p_tol**: limite superior, crescimento plausível e p do teste de tolerância (bruto e com Holm).", ler="β̄ perto de zero e U abaixo de δ sustentam custo constante."),
    "E-7.3b": dict(exp="E2, uma correlação por execução.", col="**ρ_1 … ρ_8**: Spearman de Y contra N em cada execução. **ρ̄** e seu **IC 95%** por bootstrap. **p_assoc**: p da ausência de associação, por permutação.", ler="ρ̄ perto de 1 indica Y crescente com N."),
    "E-7.3c": dict(exp="Resumo de E-7.3a por grupo.", col="**Grupo**: chave complexa ou demais. **Mínimo / Máximo**: extremos da quantidade entre as células do grupo.", ler=""),
    "E-7.3d": dict(exp="E2, regime frio.", col=TESTE, ler="Mesma análise de A7 com o tempo frio."),
    "E-7.3e": dict(exp="E2, regime quente.", col=TESTE, ler="Mesma análise de A7 com o tempo quente."),
    "E-7.3f": dict(exp="Comparação de E-7.3d e E-7.3e.", col="**β̄ frio / quente / diferença**.", ler="Diferença positiva: o custo cresce mais com a cache fria."),
    "E-7.3g": dict(exp="E2, tempo padrão.", col="Cada célula é o limite superior (95%) de q = Y/Y(43 faces) no estágio. ✓: aceito dentro de 1+ε; ✗: rejeitado.", ler="O L* é o último ✓ antes do primeiro ✗ da sequência."),
    "E-7.3h": dict(exp="E-7.3g.", col="**L\\***: último estágio aceito. **Primeiro tamanho rejeitado**.", ler=""),
    "E-7.3i": dict(exp="E2, tempo padrão: pontos de mudança de nível de Y.", col="**Nº de mudanças**. **faces / salto**: tamanho do primeiro estágio de cada novo trecho e variação do nível. **Último/primeiro trecho**: produto dos saltos.", ler=""),
    "E-7.4a": dict(exp="E1: ciclo completo de subida e descida.", col="**Execuções**: arquivos do E1 (tempo e memória). **Malha final = inicial**: execuções em que a descida restituiu a malha inicial. **Simplify recusados**: soma de fusões recusadas.", ler=""),
    "E-7.4b1": dict(exp="E1, execução de memória.", col=NXC, ler="Megabytes de memória da malha (objetos e contêiner)."),
    "E-7.4c": dict(exp="E1, execução de memória.", col="**Contêiner**: tamanho do dicionário (ou vetor), sem chaves nem valores. **Objetos**: total − contêiner. **B/face**: total / N.", ler="Contêiner igual ao do pico = a memória da tabela não foi devolvida na descida."),
    "E-7.5a": dict(exp="E3.", col=NXC, ler="Simplify sobre split no mesmo estágio. " + CEL_MEDIA),
    "E-7.5b": dict(exp="E1 (descida) sobre E2 (simplify a frio).", col=NXC, ler="Compara o simplify na descida do ciclo com o simplify isolado a frio."),
    "E-7.5c": dict(exp="E3, ablação da regra de rede.", col=NXC + " Últimas linhas: média dos estágios e custo médio da regra.", ler="Razão abaixo de 1: sem a regra o simplify é mais rápido."),
    "E-7.5d1": dict(exp="E3.", col=NXC, ler="Simplify a frio sobre o normal, medido no E3."),
    "E-7.5d2": dict(exp="E2.", col=NXC, ler="Simplify a frio sobre o padrão, medido no E2."),
    "E-7.5d3": dict(exp="Comparação de E-7.5d1 e E-7.5d2.", col=NXC, ler="Diferença absoluta entre as duas medidas independentes."),
    "E-7.6a": dict(exp="E3 estrutural.", col=NXC, ler="Acessos médios ao dicionário por chamada."),
    "E-7.6b": dict(exp="Razões das médias de E-7.2a/b.", col="Cada coluna é o quociente de duas classes; a última linha é a média dos estágios.", ler=""),
    "E-7.6c": dict(exp="E4 (campanha própria), tabela de 2²⁰ posições.", col="**hashes distintos**: valores de hash distintos entre as N chaves. **posições iniciais**: posições distintas na tabela. **Numba**: posições esperadas com hash ideal, sondagem média medida e ideal.", ler="Poucos hashes distintos ou posições iniciais concentradas elevam colisões."),
    "A4": dict(exp="E2, tempo padrão.", col="Eixos logarítmicos: N (faces) e tempo por operação (µs); uma curva por implementação.", ler="Curva horizontal = custo constante."),
    "A6": dict(exp="E2.", col="Cada ponto é o β de uma execução; o traço grande é β̄, o losango é U e a linha tracejada é δ.", ler="Tolerância atendida quando U fica abaixo da linha."),
    "A11": dict(exp="E1 memória.", col="Memória da malha (MB) contra N ao longo do ciclo; a descida é tracejada.", ler=""),
    "A12": dict(exp="E3, E1 e E2.", col="Três painéis: simplify/split, descida/frio e sem/com Λ, por N.", ler="1 = custos iguais."),
}


ALIAS = {"E-7.2b": "E-7.2a", "E-7.4b2": "E-7.4b1"}


def explicacao(id_):
    """acha o texto da tabela (id exato; senao tira os sufixos '-split', '-frio', ...)"""
    k = ALIAS.get(id_, id_)
    while k:
        if k in E:
            return E[k]
        i = k.rfind("-")
        if i <= 1:          # so sobrou o prefixo 'E-' ou nada
            break
        k = k[:i]
    return dict(exp="", col="", ler="")


def md(id_):
    e = explicacao(id_)
    out = []
    if e["exp"]:
        out.append(f"**Experimento:** {e['exp']}")
    if e["col"]:
        out.append(f"**Colunas:** {e['col']}")
    if e["ler"]:
        out.append(f"**Como ler:** {e['ler']}")
    return "\n\n".join(out)