"""Tarefa 296: o alcance do buraco negro estava largo demais. buraco_alcance 1100 -> 600 (só se ainda for 1100); a reposição
de estrelas fica por conta da reciclagem pelo buraco branco (t291/t293).
Rodar uma vez:  python3 tools/t296_buracos_de_fundo_alcance_menor.py
"""
from gd_mig import *


def migra(d):
    for v in objeto(d, 'deus')['variables']:
        if v['name'] == 'buraco_alcance' and v['value'] == 1100:
            v['value'] = 600


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'buraco_alcance' and v['value'] == 600 for v in objeto(d, 'deus')['variables']), 't296')
