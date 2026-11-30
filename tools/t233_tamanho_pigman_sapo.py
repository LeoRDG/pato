"""Tarefa 233: pigman 1,5x maior e sapo 0,75x, nas instâncias do Purgatório (tamanho próprio de cada instância).
O pé fica no mesmo chão e o meio no mesmo x. Só mexe na instância que ainda tem o tamanho de antes
(pigman 160x160, sapo 768x256); se o usuário mudou o tamanho no GDevelop, fica o dele.
Rodar uma vez:  python3 tools/t233_tamanho_pigman_sapo.py
"""
from gd_mig import *

FATOR = {'pigman': (1.5, (160, 160)), 'sapo': (0.75, (768, 256))}


def migra(d):
    L = next(l for l in d['layouts'] if l['name'] == 'Purgatorio')
    n = 0
    for i in L['instances']:
        if i['name'] in FATOR and i.get('customSize'):
            f, antes = FATOR[i['name']]
            if (i['width'], i['height']) != antes:
                continue
            w, h = i['width'] * f, i['height'] * f
            i['x'] += (i['width'] - w) / 2
            i['y'] += i['height'] - h
            i['width'], i['height'] = w, h
            n += 1
    assert n > 0


if __name__ == '__main__':
    roda(migra, lambda d: not any(i['name'] == 'pigman' and i.get('width') == 160
                                  for l in d['layouts'] if l['name'] == 'Purgatorio' for i in l['instances']), 't233')
