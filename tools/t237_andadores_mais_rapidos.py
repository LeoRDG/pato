"""Tarefa 237: inimigos que andam no chão ainda lentos.
- velocidade (perseguindo) ~1,4x: condenado_em_chamas 120 -> 170, condenado_azul 110 -> 155, condenado_inchado 130 -> 180,
  pigman 150 -> 210, sapo 100 -> 140 (com vel_inimigos_mult 1.3: 221, 202, 234, 273, 182).
- patrulha_fator 0.5 -> 0.75 nesses cinco: patrulhando andavam a metade da velocidade, agora três quartos.
Cada número só muda se ainda estiver no valor de antes.
Rodar uma vez:  python3 tools/t237_andadores_mais_rapidos.py
"""
from gd_mig import *

VEL = {'condenado_em_chamas': (120, 170), 'condenado_azul': (110, 155), 'condenado_inchado': (130, 180),
       'pigman': (150, 210), 'sapo': (100, 140)}


def migra(d):
    for obj, (velho, novo) in VEL.items():
        vs = {x['name']: x for x in objeto(d, obj)['variables']}
        if vs['velocidade']['value'] == velho:
            vs['velocidade']['value'] = novo
        if vs['patrulha_fator']['value'] == 0.5:
            vs['patrulha_fator']['value'] = 0.75


if __name__ == '__main__':
    roda(migra, lambda d: next(x for x in objeto(d, 'pigman')['variables'] if x['name'] == 'velocidade')['value'] != 150, 't237')
