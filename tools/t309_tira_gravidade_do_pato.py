"""Tarefa 309: o buraco negro do Juízo não puxa mais o pato (a gravidade da t305 era instável). Remove o evento da gravidade e as
variáveis juizo_pato_g e juizo_pato_soft. Continua engolindo o pato que encosta nele (animação de encolher e girar) e a lente.
Rodar uma vez:  python3 tools/t309_tira_gravidade_do_pato.py
"""
from gd_mig import *


def migra(d):
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    antes = len(j['events'])
    j['events'] = [e for e in j['events'] if not any('juizo_pato_g' in a['parameters'][-1] for a in e.get('actions', []))]
    assert len(j['events']) == antes - 1
    deus = objeto(d, 'deus')
    deus['variables'] = [v for v in deus['variables'] if v['name'] not in ('juizo_pato_g', 'juizo_pato_soft')]


if __name__ == '__main__':
    roda(migra, lambda d: not any(v['name'] == 'juizo_pato_g' for v in objeto(d, 'deus')['variables']), 't309')
