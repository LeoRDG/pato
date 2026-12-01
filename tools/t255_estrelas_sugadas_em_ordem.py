"""Tarefa 255: no Juízo, Deus suga as estrelas em ordem, das mais perto para as mais longe, e mais devagar.
Antes cada estrela saía num instante sorteado em juizo_sugar_espalha (1 s) e todas aceleravam com juizo_sugar_acel
(2600), então chegavam quase juntas e rápido demais. Agora, com a profundidade da t254 (estrela.prof, 1 = perto):
- a saída continua dentro de juizo_sugar_espalha, mas a parte estrela_suga_ordem (0.8) dela vem da profundidade
  (as de perto saem primeiro) e o resto é sorteado: atraso = espalha * ((1 - prof) * ordem + RandomFloat(1 - ordem));
- a aceleração vira juizo_sugar_acel * estrela_suga_acel_k (0.55) * um fator de estrela_suga_acel_longe (0.6) nas de
  longe a 1 nas de perto, então as de perto também chegam antes.
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t255_estrelas_sugadas_em_ordem.py
"""
from gd_mig import *

ids = Ids('t255')
VARS_DEUS = [('estrela_suga_ordem', 0.8), ('estrela_suga_acel_k', 0.55), ('estrela_suga_acel_longe', 0.6)]

ATRASO_VELHO = 'RandomFloatInRange(0, deus.juizo_sugar_espalha)'
ATRASO_NOVO = ('deus.juizo_sugar_espalha * ((1 - estrela.prof) * deus.estrela_suga_ordem + '
               'RandomFloat(1 - deus.estrela_suga_ordem))')
ACEL_VELHO = 'deus.juizo_sugar_acel * TimeDelta()'
ACEL_NOVO = ('deus.juizo_sugar_acel * deus.estrela_suga_acel_k * (deus.estrela_suga_acel_longe + '
             '(1 - deus.estrela_suga_acel_longe) * estrela.prof) * TimeDelta()')


def acoes(d, var):
    deus = acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events']
    return [a for e in todos(deus) for a in e.get('actions', [])
            if a['type']['value'] == 'SetNumberObjectVariable' and a['parameters'][:2] == ['estrela', var]]


def troca(d, var, velho, novo):
    (a,) = [a for a in acoes(d, var) if a['parameters'][3] == velho]
    a['parameters'][3] = novo


def migra(d):
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', VARS_DEUS)
    troca(d, 'atraso', ATRASO_VELHO, ATRASO_NOVO)
    troca(d, 'v', ACEL_VELHO, ACEL_NOVO)


if __name__ == '__main__':
    roda(migra, lambda d: any('estrela_suga_ordem' in a['parameters'][3] for a in acoes(d, 'atraso')), 't255')
