"""Tarefa 306: o jogo travava com tantas estrelas (590 objetos com vários eventos cada um, principalmente na sucção do Juízo).
estrela_qtd 240 -> 180 e estrela_poeira_qtd 350 -> 100 (só se ainda forem os valores da t304).
Rodar uma vez:  python3 tools/t306_menos_particulas.py
"""
from gd_mig import *


def migra(d):
    for v in objeto(d, 'deus')['variables']:
        for n, a, b in (('estrela_qtd', 240, 180), ('estrela_poeira_qtd', 350, 100)):
            if v['name'] == n and v['value'] == a:
                v['value'] = b


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'estrela_poeira_qtd' and v['value'] == 100 for v in objeto(d, 'deus')['variables']), 't306')
