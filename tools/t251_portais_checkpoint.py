"""Tarefa 251: todo portal fora dos hubs é checkpoint.
No evento "Entrar no portal" (folha Portais), o ponto de volta só era marcado se portal.cena fosse "hub" e a cena
atual não fosse "hub" (escritos sem aspas e em minúsculas, enquanto as cenas se chamam Hub, HubPurgatorio...).
Agora a condição é só: portal não final e cena atual que não é um hub (o nome não começa com "Hub"). Vale para os
dois caminhos (encostando e com E). O portal final continua concluindo a fase.
Rodar uma vez:  python3 tools/t251_portais_checkpoint.py
"""
from gd_mig import *

NOVA = X('BuiltinCommonInstructions::CompareNumbers', 'StrFind(CurrentSceneName(), "Hub")', '!=', '0')


def alvos(d):
    g = acha(folha(d, 'Portais')['events'], 'Entrar no portal')['events']
    for e in g:
        for s in e.get('events') or []:
            if any(c['type']['value'] == 'SetBooleanVariable' and c['parameters'][:2] == ['waypoints[CurrentSceneName()].ativo', 'True']
                   for c in s.get('actions', [])):
                yield s


def migra(d):
    n = 0
    for s in alvos(d):
        s['conditions'] = [c for c in s['conditions'] if not (
            (c['type']['value'] == 'StringObjectVariable' and c['parameters'][:2] == ['portal', 'cena']) or
            (c['type']['value'] == 'BuiltinCommonInstructions::CompareStrings' and c['parameters'][0] == 'CurrentSceneName()'))]
        s['conditions'].append(NOVA)
        n += 1
    assert n == 2, n


if __name__ == '__main__':
    roda(migra, lambda d: any(NOVA in s['conditions'] for s in alvos(d)), 't251')
