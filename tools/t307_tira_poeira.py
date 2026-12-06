"""Tarefa 307: remove a poeira estelar (t304): o segundo Repeat de criação e as variáveis estrela_poeira_*.
estrela_qtd continua como está.
Rodar uma vez:  python3 tools/t307_tira_poeira.py
"""
from gd_mig import *


def migra(d):
    deus = objeto(d, 'deus')
    deus['variables'] = [v for v in deus['variables'] if not v['name'].startswith('estrela_poeira_')]
    est = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')['events']
    (cria,) = [e for e in est if any(c['parameters'][:3] == ['', 'estrela', '='] for c in e.get('conditions', [])) and e.get('events')]
    cria['events'] = [s for s in cria['events'] if s.get('repeatExpression') != 'deus.estrela_poeira_qtd']
    assert len(cria['events']) == 1


if __name__ == '__main__':
    roda(migra, lambda d: not any(v['name'] == 'estrela_poeira_qtd' for v in objeto(d, 'deus')['variables']), 't307')
