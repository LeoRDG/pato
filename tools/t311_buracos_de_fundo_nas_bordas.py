"""Tarefa 311: buracos de fundo na mesma altura, no meio da tela, perto das bordas: negro (800, 0), branco (-800, 0) em relação ao
centro da câmera (só se ainda estiverem nos valores da t288: negro 560,170; branco -700,-220).
Rodar uma vez:  python3 tools/t311_buracos_de_fundo_nas_bordas.py
"""
from gd_mig import *

NOVOS = {'buraco_negro_x': (560, 800), 'buraco_negro_y': (170, 0), 'buraco_branco_x': (-700, -800), 'buraco_branco_y': (-220, 0)}


def migra(d):
    for v in objeto(d, 'deus')['variables']:
        if v['name'] in NOVOS and v['value'] == NOVOS[v['name']][0]:
            v['value'] = NOVOS[v['name']][1]


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'buraco_negro_x' and v['value'] == 800 for v in objeto(d, 'deus')['variables']), 't311')
