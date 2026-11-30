"""Tarefa 232: Paraíso com portais normais.

- O checkpoint_empireo (o portal com asas antes da luta com Deus) vira um portal comum, no mesmo lugar: leva ao hub e
  salva o ponto de volta, como os portais do meio do Inferno e do Purgatório. Como fica no caminho da luta, abre com
  E / botão de usar (entrar_com_e), para não mandar ao hub quem só passa. Tocar nele continua dando as asas e marcando
  o ponto de volta (guardiao), com o som de antes (variável de cena asas_som_volume, que era checkpoint_empireo.som_volume).
  Sai o objeto checkpoint_empireo (e as imagens dele).
- Depois de matar Deus aparece um portal final (final = verdadeiro) no chão da área da luta, como nas outras fases:
  abre quando o chefe final morre e conclui a fase (resultado da corrida). Sai a saída automática ("Saída no Empíreo"),
  que terminava a fase assim que a luta acabava.
Rodar uma vez:  python3 tools/t232_portais_paraiso.py
"""
import os
import uuid
from gd_mig import *

LARG, ALT = 160, 224            # tamanho do sprite do portal
CHAO = -4096                    # chão da área do Empíreo
FINAL_CX = 11776                # meio da área da luta (saida_x_min 11392 .. saida_x_max 12160)


def u():
    return str(uuid.uuid4())


def inst(x, y, z, variaveis):
    return {'angle': 0, 'customSize': False, 'height': 0, 'keepRatio': True, 'layer': '', 'name': 'portal', 'persistentUuid': u(),
            'width': 0, 'x': x, 'y': y, 'zOrder': z, 'numberProperties': [], 'stringProperties': [],
            'initialVariables': [{'name': n, 'persistentUuid': u(), 'type': 'boolean', 'value': True} for n in variaveis]}


def migra(d):
    L = next(l for l in d['layouts'] if l['name'] == 'Paraiso')
    (cp,) = [i for i in L['instances'] if i['name'] == 'checkpoint_empireo']
    cobj = objeto(d, 'checkpoint_empireo')
    cw, ch = 192, 192
    cx, cy = cp['x'] + cw / 2, cp['y'] + ch / 2
    L['instances'].remove(cp)
    L['instances'].append(inst(round(cx - LARG / 2), round(cp['y'] + ch - ALT), cp['zOrder'], ['entrar_com_e']))
    L['instances'].append(inst(FINAL_CX - LARG // 2, CHAO - ALT, cp['zOrder'], ['final']))
    vol = next(v['value'] for v in cobj['variables'] if v['name'] == 'som_volume')
    L['variables'].append({'name': 'asas_som_volume', 'persistentUuid': u(), 'type': 'number', 'value': vol})

    # asas: tocar no portal do meio (não no final)
    g = acha(L['events'], 'Checkpoint do Empíreo')
    toca = g['events'][2]
    assert toca['conditions'][0]['parameters'][:2] == ['pato', 'checkpoint_empireo']
    toca['conditions'][0] = X('CollisionNP', 'pato', 'portal', '', '', '')
    toca['conditions'].insert(1, X('BooleanObjectVariable', 'portal', 'final', 'False', ''))
    acoes = []
    for a in toca['actions']:
        if a['parameters'][:1] == ['checkpoint_empireo']:
            continue
        a['parameters'] = [p.replace('checkpoint_empireo.som_volume', 'asas_som_volume').replace('checkpoint_empireo.', 'portal.') for p in a['parameters']]
        acoes.append(a)
    toca['actions'] = acoes

    # sai a saída automática (o portal final faz a conclusão)
    i = next(i for i, e in enumerate(L['events']) if e.get('name') == 'Saída no Empíreo')
    del L['events'][i]

    d['objects'].remove(cobj)

    def tira_da_pasta(no):
        filhos = no.get('children') or []
        no_ = [c for c in filhos if c.get('objectName') != 'checkpoint_empireo']
        if filhos:
            no['children'] = no_
        for c in no_:
            tira_da_pasta(c)
    tira_da_pasta(d['objectsFolderStructure'])
    imgs = [r['file'] for r in d['resources']['resources'] if 'checkpoint_empireo/' in r['file']]
    d['resources']['resources'] = [r for r in d['resources']['resources'] if 'checkpoint_empireo/' not in r['file']]
    for f in imgs:                      # as imagens do portal com asas saem junto
        if os.path.exists(f):
            os.remove(f)
    assert '"checkpoint_empireo"' not in json.dumps(d)
    assert 'checkpoint_empireo' not in json.dumps(L['events']) + json.dumps(L['instances'])


if __name__ == '__main__':
    roda(migra, lambda d: objeto(d, 'checkpoint_empireo') is None, 't232')
