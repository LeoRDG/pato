"""Tarefa 241: o demônio do cutelo (demonio_chefe) soltava moedas demais: qtd_moedas 60 -> 25
(com as chances de x5/x10 da t236, ~1050 -> ~440 em média). Só muda se ainda estiver em 60.
Rodar uma vez:  python3 tools/t241_moedas_demonio_cutelo.py
"""
from gd_mig import *


def migra(d):
    v = next(x for x in objeto(d, 'demonio_chefe')['variables'] if x['name'] == 'qtd_moedas')
    if v['value'] == 60:
        v['value'] = 25


if __name__ == '__main__':
    roda(migra, lambda d: next(x for x in objeto(d, 'demonio_chefe')['variables'] if x['name'] == 'qtd_moedas')['value'] != 60, 't241')
