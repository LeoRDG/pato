"""Tarefa 286: as moedas do Diabo (chefe do Inferno) deixam de ser lançadas para cair nas pontes. Com a moeda pousando nas pontes (t284) e
sendo resgatada quando se perde (t284/t285), elas caem como as de qualquer inimigo. Remove o grupo "Moedas do chefe" de CenarioInferno
(o cálculo do arco até a ponte e a colisão com alvo_ponte). As variáveis (alvo_ponte, ponte_*, moedas_ponte_tempo_*) ficam, sem uso.
Rodar uma vez:  python3 tools/t286_moedas_chefe_sem_alvo.py
"""
from gd_mig import *


def pai(evs):
    for e in evs:
        if e.get('name') == 'Moedas do chefe':
            return evs
        r = pai(e.get('events') or [])
        if r is not None:
            return r


def migra(d):
    evs = pai(folha(d, 'CenarioInferno')['events'])
    evs[:] = [e for e in evs if e.get('name') != 'Moedas do chefe']


def ja_aplicada(d):
    return acha(folha(d, 'CenarioInferno')['events'], 'Moedas do chefe') is None


if __name__ == '__main__':
    roda(migra, ja_aplicada, 't286')
