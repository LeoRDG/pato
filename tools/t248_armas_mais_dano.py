"""Tarefa 248: todas as armas causam 10% mais dano.
Multiplica por FATOR o dano (por tiro) e o dano_explosao das 7 armas do grupo Arma, a partir dos valores atuais
(o que estiver no jogo.json, inclusive ajustes feitos no editor). Fica com até 2 casas: o acerto e o painel de
atributos já arredondam. mult_dano não muda (é recalculado pelas melhorias da loja).
Rodar uma vez:  python3 tools/t248_armas_mais_dano.py
"""
from gd_mig import *

FATOR = 1.1


def armas(d):
    nomes = [o['name'] for o in next(g for g in d['objectsGroups'] if g['name'] == 'Arma')['objects']]
    return [objeto(d, n) for n in nomes]


def migra(d):
    for o in armas(d):
        for v in o['variables']:
            if v['name'] in ('dano', 'dano_explosao') and v.get('value'):
                antes = v['value']
                v['value'] = round(antes * FATOR, 2)
                print(f"{o['name']}.{v['name']}: {antes} -> {v['value']}")


if __name__ == '__main__':
    # os danos eram todos inteiros; depois do aumento há decimais (31.9, 8.8, ...)
    roda(migra, lambda d: any(isinstance(v.get('value'), float) and v['value'] != int(v['value'])
                              for o in armas(d) for v in o['variables'] if v['name'] in ('dano', 'dano_explosao')),
         't248')
