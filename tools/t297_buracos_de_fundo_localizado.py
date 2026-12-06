"""Tarefa 297: o efeito dos buracos de fundo ocupava metade da tela. Agora é local e discreto:
buraco_alcance 600 -> 300, buraco_recicla_max 4 -> 30 (poucas estrelas voltam ao branco por vez) e buraco_jato_espalha 40 -> 25
(só se ainda forem os valores anteriores).
Rodar uma vez:  python3 tools/t297_buracos_de_fundo_localizado.py
"""
from gd_mig import *


def migra(d):
    for v in objeto(d, 'deus')['variables']:
        for n, a, b in (('buraco_alcance', 600, 300), ('buraco_recicla_max', 4, 30), ('buraco_jato_espalha', 40, 25)):
            if v['name'] == n and v['value'] == a:
                v['value'] = b


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'buraco_alcance' and v['value'] == 300 for v in objeto(d, 'deus')['variables']), 't297')
