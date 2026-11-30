"""Tarefa 240: demônio do cutelo (demonio_chefe, chefe do Inferno) mais rápido e com um pouco mais de vida.
- velocidade 140 -> 190 (com vel_inimigos_mult 1.3: 182 -> 247; na fúria ainda vezes furia_ritmo);
- ataque_espera 1.8 -> 1.4 s entre um ataque e outro;
- vida/max_vida 3000 -> 5000.
O ritmo (que cronometra animações e a lava) fica como está. Cada número só muda se ainda estiver no valor de antes.
Rodar uma vez:  python3 tools/t240_demonio_cutelo.py
"""
from gd_mig import *

MUDA = [('velocidade', 140, 190), ('ataque_espera', 1.8, 1.4), ('vida', 3000, 5000), ('max_vida', 3000, 5000)]


def migra(d):
    vs = {x['name']: x for x in objeto(d, 'demonio_chefe')['variables']}
    for nome, velho, novo in MUDA:
        if vs[nome]['value'] == velho:
            vs[nome]['value'] = novo


if __name__ == '__main__':
    roda(migra, lambda d: next(x for x in objeto(d, 'demonio_chefe')['variables'] if x['name'] == 'velocidade')['value'] != 140, 't240')
