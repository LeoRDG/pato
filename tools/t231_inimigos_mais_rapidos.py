"""Tarefa 231: inimigos mais rápidos.

O pato corre a 700 e os inimigos se arrastavam: dava para ignorar quase todos. Nova global vel_inimigos_mult (1.3)
multiplica, quando cada inimigo nasce (junto com a vida, em Inimigos > preparar), as variáveis de movimento dele:
velocidade, patrulha_vel, mergulho_vel, investida_vel, carga_vel, fuga_vel, rolagem_vel, voo_vel e segue (a taxa
com que cabeca_voadora e os anjos seguem o pato). Vale para todos, chefes inclusive (menos o trader).
Os que andam no chão eram os mais lentos (80-130) e sobem também a base: condenado_em_chamas 90 -> 120,
condenado_azul 90 -> 110, condenado_inchado 120 -> 130, pigman 130 -> 150, sapo 80 -> 100, mina_demoniaca 70 -> 85
(com o multiplicador: 156, 143, 169, 195, 130, 110).
Cada número só muda se ainda estiver no valor de antes (se o usuário mudou no GDevelop, fica o dele).
Rodar uma vez:  python3 tools/t231_inimigos_mais_rapidos.py
"""
import uuid
from gd_mig import *

MULT = 1.3
VARS = ('velocidade', 'patrulha_vel', 'mergulho_vel', 'investida_vel', 'carga_vel', 'fuga_vel', 'rolagem_vel', 'voo_vel', 'segue')
BASE = {'condenado_em_chamas': (90, 120), 'condenado_azul': (90, 110), 'condenado_inchado': (120, 130),
        'pigman': (130, 150), 'sapo': (80, 100), 'mina_demoniaca': (70, 85)}


def migra(d):
    d['variables'].append({'name': 'vel_inimigos_mult', 'persistentUuid': str(uuid.uuid4()), 'type': 'number', 'value': MULT})
    for obj, (velho, novo) in BASE.items():
        v = next(x for x in objeto(d, obj)['variables'] if x['name'] == 'velocidade')
        if v['value'] == velho:
            v['value'] = novo
    prep = folha(d, 'Inimigos')['events'][0]['events'][1]
    assert prep['conditions'][0]['parameters'][:3] == ['Inimigo', 'preparado', 'False']
    assert prep['events'][0]['actions'][0]['parameters'][:3] == ['Inimigo', 'max_vida', '*']
    prep['events'].insert(1, ev([X('BuiltinCommonInstructions::CompareStrings', 'Inimigo.ObjectName()', '!=', '"trader"')],
                                [X('SetNumberObjectVariable', 'Inimigo', n, '*', 'GlobalVariable(vel_inimigos_mult)') for n in VARS]))


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'vel_inimigos_mult' for v in d['variables']), 't231')
