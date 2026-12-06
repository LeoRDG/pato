"""Tarefa 295: movimento mais calmo. buraco_g 5000000 -> 2500000, buraco_jato_min/max 600/1200 -> 250/500, buraco_jato_atrito
0.35 -> 0.12 (só se ainda forem os valores da t294/t290), para as estrelas lançadas do branco ainda chegarem ao negro.
Rodar uma vez:  python3 tools/t295_buracos_de_fundo_mais_lentos.py
"""
from gd_mig import *


def migra(d):
    for v in objeto(d, 'deus')['variables']:
        for n, a, b in (('buraco_g', 5000000, 2500000), ('buraco_jato_min', 600, 250), ('buraco_jato_max', 1200, 500), ('buraco_jato_atrito', 0.35, 0.12)):
            if v['name'] == n and v['value'] == a:
                v['value'] = b


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'buraco_g' and v['value'] == 2500000 for v in objeto(d, 'deus')['variables']), 't295')
