"""Tarefa 247: todo portal só entra com E (ou o botão usar no celular), e um portal novo antes do Cutulu.
1. O padrão da variável entrar_com_e do objeto portal passa a True (era False: os portais das fases entravam só de
   encostar). Instâncias que forçavam False deixam de forçar.
2. Portal novo no Purgatório, no começo do chão da arena do Cutulu (o pato chega pelo poço da esquerda), como o
   portal que o Inferno tem antes do chefe: marca o ponto de volta e leva ao hub.
Rodar uma vez:  python3 tools/t247_portais_com_e.py
"""
from gd_mig import *

ids = Ids('t247')
POS_CUTULU = (-380, -14899)   # canto de cima; a base fica no chão da arena (y -14656), longe do Cutulu (x 1645)


def migra(d):
    v = next(v for v in objeto(d, 'portal')['variables'] if v['name'] == 'entrar_com_e')
    v['value'] = True
    for c in d['layouts']:
        for i in c['instances']:
            if i['name'] == 'portal':
                i['initialVariables'] = [x for x in i['initialVariables']
                                         if not (x['name'] == 'entrar_com_e' and x.get('value') is False)]
    P = cena(d, 'Purgatorio')['instances']
    z = next(i['zOrder'] for i in P if i['name'] == 'portal')
    P.append(inst(ids, 'portal', 'purgatorio/antes_do_cutulu', *POS_CUTULU, z))


if __name__ == '__main__':
    roda(migra, lambda d: any(i.get('persistentUuid') == ids('inst/purgatorio/antes_do_cutulu')
                              for i in cena(d, 'Purgatorio')['instances']), 't247')
