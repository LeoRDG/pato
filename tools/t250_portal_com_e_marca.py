"""Tarefa 250: entrar no portal com E também marca o ponto de volta e conclui a fase.
No evento "Entrar no portal" (folha Portais), só o caminho de entrar encostando (entrar_com_e falso) tinha os
subeventos que marcam o waypoint (portal que leva ao hub) e concluem a fase (portal final). Desde a t247 todo portal
entra com E, então nenhum checkpoint marcava mais. Copia esses subeventos para o caminho com E.
Rodar uma vez:  python3 tools/t250_portal_com_e_marca.py
"""
import copy
from gd_mig import *


def caminhos(d):
    g = acha(folha(d, 'Portais')['events'], 'Entrar no portal')['events']
    com_e = lambda e: any(c['type']['value'] == 'BooleanObjectVariable' and c['parameters'][:3] == ['portal', 'entrar_com_e', 'True']
                          for c in e.get('conditions', []))
    sem_e = lambda e: any(c['type']['value'] == 'BooleanObjectVariable' and c['parameters'][:3] == ['portal', 'entrar_com_e', 'False']
                          for c in e.get('conditions', []))
    return next(e for e in g if sem_e(e)), next(e for e in g if com_e(e))


def migra(d):
    sem, com = caminhos(d)
    com['events'] = copy.deepcopy(sem['events'])


if __name__ == '__main__':
    roda(migra, lambda d: bool(caminhos(d)[1].get('events')), 't250')
