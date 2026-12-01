"""Tarefa 258 (complemento da t257): o buraco branco acende de verdade.
A camada Luz multiplica a cena pela luz ambiente (luz_ambiente_normal, lilás), então o branco do buraco saía lilás e
apagado. Uma luz nova (luz_buraco_branco, Lighting::LightObject na camada Luz) fica no centro do buraco branco:
raio juizo_buraco_raio * juizo_branco_s * juizo_branco_luz_raio_k (3.5), cor juizo_branco_luz_cor (branco). Ela surge
com o estouro do buraco (mesmo juizo_branco_s), fica com raio 0 enquanto ele está fechado e é apagada junto.
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t258_buraco_branco_luz.py
"""
from gd_mig import *

ids = Ids('t258')
VARS_DEUS = [('juizo_branco_luz_raio_k', 3.5), ('juizo_branco_luz_cor', '255;255;255')]
CX, CY = 'CameraCenterX("", 0)', 'CameraCenterY("", 0)'
LUZ = 'luz_buraco_branco'


def tem(e, tipo, *inicio):
    return any(a['type']['value'] == tipo and a['parameters'][:len(inicio)] == list(inicio) for a in e.get('actions', []))


def deus_evs(d):
    return acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events']


def migra(d):
    poe_objeto(d, {'assetStoreId': '', 'name': LUZ, 'persistentUuid': ids('obj/' + LUZ), 'type': 'Lighting::LightObject',
                   'variables': [], 'effects': [], 'behaviors': [],
                   'content': {'radius': 0, 'color': '255;255;255', 'texture': '', 'debugMode': False}}, 'inimigos/chefe')
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', VARS_DEUS)

    j = acha(deus_evs(d), 'Juízo: o feixe')
    evs = list(todos(j['events']))
    (comeco,) = [e for e in evs if tem(e, 'Create', '', 'juizo_branco_luz')]
    comeco['actions'] += [X('Create', '', LUZ, f'{CX} + deus.juizo_branco_dx', f'{CY} + deus.juizo_branco_dy', '"Luz"'),
                          X('Lighting::SetRadius', LUZ, '0')]
    (aberto,) = [e for e in evs if tem(e, 'SetXY', 'juizo_branco_luz')]
    aberto['actions'] += [
        X('SetXY', LUZ, '=', f'{CX} + deus.juizo_branco_dx', '=', f'{CY} + deus.juizo_branco_dy'),
        X('Lighting::SetRadius', LUZ, 'deus.juizo_buraco_raio * deus.juizo_branco_s * deus.juizo_branco_luz_raio_k'),
        X('Lighting::SetColor', LUZ, 'deus.juizo_branco_luz_cor'),
    ]
    (fechado,) = [e for e in evs if tem(e, 'OpacityCapability::OpacityBehavior::SetValue', 'juizo_branco_luz')
                  and not tem(e, 'SetXY', 'juizo_branco_luz') and not tem(e, 'Create', '', 'juizo_branco_luz')]
    fechado['actions'].append(X('Lighting::SetRadius', LUZ, '0'))

    n = 0
    for e in todos(deus_evs(d)):
        acts = e.get('actions', [])
        for a in list(acts):
            if a['type']['value'] == 'Delete' and a['parameters'][0] == 'juizo_branco_luz':
                acts.insert(acts.index(a) + 1, X('Delete', LUZ, ''))
                n += 1
    assert n >= 3, n


if __name__ == '__main__':
    roda(migra, lambda d: objeto(d, LUZ) is not None, 't258')
