# RESULTADOS DO TESTE DE TOLERANCIA (gerado por teste_tolerancia.py)

## Classe byte (execucoes: 2, eps=0.2)

### split
- N: 43 -> 2103; delta=0.0469
- beta medio=0.0963, limite superior 95%=0.4806 (crescimento maximo plausivel 548.5%), p_Holm=0.7173
- Teste A: rho medio=0.700, p=0.1096, IC95=0.400..1.000
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=2 (todos aceitos: False)
- Ponto de mudanca: estagios [2] (N~[545]), saltos [44.7]%
### simplify
- N: 43 -> 2103; delta=0.0469
- beta medio=-0.0224, limite superior 95%=0.3570 (crescimento maximo plausivel 301.0%), p_Holm=0.4549
- Teste A: rho medio=0.400, p=0.4202, IC95=-0.200..1.000
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=3 (todos aceitos: True)
- Ponto de mudanca: estagios [2] (N~[545]), saltos [15.6]%

## Classe dotted (execucoes: 2, eps=0.2)

### split
- N: 43 -> 2103; delta=0.0469
- beta medio=0.0857, limite superior 95%=0.3702 (crescimento maximo plausivel 322.1%), p_Holm=0.7262
- Teste A: rho medio=0.400, p=0.4185, IC95=0.000..0.800
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=2 (todos aceitos: False)
- Ponto de mudanca: estagios [2] (N~[545]), saltos [19.8]%
### simplify
- N: 43 -> 2103; delta=0.0469
- beta medio=0.0172, limite superior 95%=0.0342 (crescimento maximo plausivel 14.2%), p_Holm=0.0575
- Teste A: rho medio=0.400, p=0.4193, IC95=0.400..0.400
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=3 (todos aceitos: True)
- Ponto de mudanca: nenhum detectado

## Classe floatkey (execucoes: 2, eps=0.2)

### split
- N: 43 -> 2103; delta=0.0469
- beta medio=0.1289, limite superior 95%=0.5802 (crescimento maximo plausivel 855.4%), p_Holm=0.7718
- Teste A: rho medio=0.700, p=0.1096, IC95=0.400..1.000
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=2 (todos aceitos: False)
- Ponto de mudanca: nenhum detectado
### simplify
- N: 43 -> 2103; delta=0.0469
- beta medio=0.0202, limite superior 95%=0.1400 (crescimento maximo plausivel 72.4%), p_Holm=0.3936
- Teste A: rho medio=0.600, p=0.2098, IC95=0.400..0.800
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=3 (todos aceitos: True)
- Ponto de mudanca: estagios [2] (N~[545]), saltos [3.0]%

Avisos: {"x1": ["controle (split) instavel: CV=0.25"]}

## Classe intkey (execucoes: 2, eps=0.2)

### split
- N: 43 -> 2103; delta=0.0469
- beta medio=0.0914, limite superior 95%=0.2074 (crescimento maximo plausivel 124.1%), p_Holm=0.8753
- Teste A: rho medio=0.900, p=0.0231, IC95=0.800..1.000
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=2 (todos aceitos: False)
- Ponto de mudanca: nenhum detectado
### simplify
- N: 43 -> 2103; delta=0.0469
- beta medio=-0.0226, limite superior 95%=-0.0090 (crescimento maximo plausivel -3.4%), p_Holm=0.0198
- Teste A: rho medio=-0.400, p=0.4187, IC95=-0.400..-0.400
- Veredito: O(1) dentro da tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=3 (todos aceitos: True)
- Ponto de mudanca: nenhum detectado

## Classe numba (execucoes: 2, eps=0.2)

### split
- N: 43 -> 2103; delta=0.0469
- beta medio=-0.0429, limite superior 95%=0.5068 (crescimento maximo plausivel 618.0%), p_Holm=0.4904
- Teste A: rho medio=0.000, p=1.0000, IC95=-0.600..0.600
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=2 (todos aceitos: False)
- Ponto de mudanca: nenhum detectado
### simplify
- N: 43 -> 2103; delta=0.0469
- beta medio=0.0465, limite superior 95%=0.2227 (crescimento maximo plausivel 137.8%), p_Holm=0.4956
- Teste A: rho medio=0.400, p=0.4188, IC95=0.400..0.400
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=2 (todos aceitos: False)
- Ponto de mudanca: nenhum detectado

Avisos: {"x0": ["controle (split) instavel: CV=0.34", "controle (simplify) instavel: CV=0.37"]}

## Classe slots (execucoes: 2, eps=0.2)

### split
- N: 43 -> 2103; delta=0.0469
- beta medio=0.1948, limite superior 95%=0.7002 (crescimento maximo plausivel 1423.5%), p_Holm=1.0000
- Teste A: rho medio=0.600, p=0.2111, IC95=0.400..0.800
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=2 (todos aceitos: False)
- Ponto de mudanca: estagios [2] (N~[545]), saltos [63.7]%
### simplify
- N: 43 -> 2103; delta=0.0469
- beta medio=0.0479, limite superior 95%=0.0526 (crescimento maximo plausivel 22.7%), p_Holm=1.0000
- Teste A: rho medio=0.500, p=0.2935, IC95=0.400..0.600
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=3 (todos aceitos: True)
- Ponto de mudanca: estagios [2] (N~[545]), saltos [43.3]%

Avisos: {"x0": ["controle (split) instavel: CV=0.22"], "x1": ["controle (split) instavel: CV=0.38", "controle (simplify) instavel: CV=0.24"]}

## Classe sorted (execucoes: 2, eps=0.2)

### split
- N: 43 -> 2103; delta=0.0469
- beta medio=0.0465, limite superior 95%=0.0576 (crescimento maximo plausivel 25.1%), p_Holm=0.4263
- Teste A: rho medio=0.900, p=0.0232, IC95=0.800..1.000
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=3 (todos aceitos: True)
- Ponto de mudanca: estagios [2] (N~[545]), saltos [17.7]%
### simplify
- N: 43 -> 2103; delta=0.0469
- beta medio=0.0271, limite superior 95%=0.0741 (crescimento maximo plausivel 33.4%), p_Holm=0.2291
- Teste A: rho medio=1.000, p=0.0031, IC95=1.000..1.000
- Veredito: NAO se pode afirmar O(1) na tolerancia
- Ate que estagio e O(1) (sequencia fixa): L*=3 (todos aceitos: True)
- Ponto de mudanca: estagios [2] (N~[545]), saltos [4.2]%
