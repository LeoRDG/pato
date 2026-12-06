"""Tarefa 294: gravidade dos buracos de fundo menor. buraco_g 19000000 -> 5000000 (só se ainda for o valor da t287).
Rodar uma vez:  python3 tools/t294_buracos_de_fundo_gravidade_menor.py
"""
from gd_mig import *


def migra(d):
    for v in objeto(d, 'deus')['variables']:
        if v['name'] == 'buraco_g' and v['value'] == 19000000:
            v['value'] = 5000000


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'buraco_g' and v['value'] == 5000000 for v in objeto(d, 'deus')['variables']), 't294')
