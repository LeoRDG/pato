"""Tarefa 292: o buraco negro puxa o céu todo (a gravidade vale de longe, só fraca), e não só uma região de 620 px que se esvaziava.
buraco_alcance 620 -> 2400 e buraco_ttl 14 -> 40 (só se ainda forem os valores da t291/t287).
Rodar uma vez:  python3 tools/t292_buracos_de_fundo_alcance_longo.py
"""
from gd_mig import *


def migra(d):
    for v in objeto(d, 'deus')['variables']:
        if v['name'] == 'buraco_alcance' and v['value'] == 620:
            v['value'] = 2400
        if v['name'] == 'buraco_ttl' and v['value'] == 14:
            v['value'] = 40


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'buraco_alcance' and v['value'] == 2400 for v in objeto(d, 'deus')['variables']), 't292')
