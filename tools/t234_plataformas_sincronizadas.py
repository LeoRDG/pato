"""Tarefa 234: plataformas sincronizadas (plataforma_movel com sincronia "ponte_inferno", no Inferno) 1,5x mais rápidas:
velocidade 200 -> 300 e 251 -> 377 (variável da instância). Só muda se ainda estiver no valor de antes.
Rodar uma vez:  python3 tools/t234_plataformas_sincronizadas.py
"""
from gd_mig import *

MUDA = {200: 300, 251: 377}


def migra(d):
    n = 0
    for l in d['layouts']:
        for i in l['instances']:
            if i['name'] != 'plataforma_movel':
                continue
            iv = {v['name']: v for v in i['initialVariables']}
            if iv.get('sincronia', {}).get('value') and iv.get('velocidade', {}).get('value') in MUDA:
                iv['velocidade']['value'] = MUDA[iv['velocidade']['value']]
                n += 1
    assert n == 2, n


if __name__ == '__main__':
    roda(migra, lambda d: any(v.get('value') == 377 for l in d['layouts'] for i in l['instances'] if i['name'] == 'plataforma_movel'
                              for v in i['initialVariables'] if v['name'] == 'velocidade'), 't234')
