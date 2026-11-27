"""Tarefa 223: o ofanim leva dano sempre e voa mais alto.

Fechado, o ofanim ficava invulnerável e refletia as balas (invulneravel e reflete ligados nos eventos de abrir e fechar),
então só dava para machucá-lo nos aberto_tempo s em que abria; e perseguia a altura (200) px acima do pato, perto demais
para desviar do anel de luz. Agora:
- os eventos de abrir e fechar não mexem mais em invulneravel nem em reflete (o ciclo aberto/fechado continua: ele só
  atira o anel aberto);
- o valor inicial de invulneravel e reflete do ofanim vira falso (só se ainda estiver verdadeiro, o valor de antes);
- altura vai de 200 para ALTURA (só se ainda estiver em 200; se o usuário mudou no GDevelop, fica o dele).
Rodar uma vez:  python3 tools/t223_ofanim_sem_invulneravel.py
"""
from gd_mig import *

ALTURA_VELHA, ALTURA = 200, 400


def migra(d):
    g = acha(folha(d, 'InimigosParaiso')['events'], 'Ofanim (roda de olhos)')
    tirou = 0
    for e in todos(g['events']):
        antes = len(e.get('actions') or [])
        e['actions'] = [a for a in e.get('actions') or []
                        if not (a['type']['value'] == 'SetBooleanObjectVariable'
                                and a['parameters'][:2] in (['ofanim', 'invulneravel'], ['ofanim', 'reflete']))]
        tirou += antes - len(e['actions'])
    assert tirou == 4, tirou
    obj = objeto(d, 'ofanim')
    for v in obj['variables']:
        if v['name'] in ('invulneravel', 'reflete') and v['value'] is True:
            v['value'] = False
        if v['name'] == 'altura' and v['value'] == ALTURA_VELHA:
            v['value'] = ALTURA


if __name__ == '__main__':
    def ja(d):
        g = acha(folha(d, 'InimigosParaiso')['events'], 'Ofanim (roda de olhos)')
        return not any(a['parameters'][:2] == ['ofanim', 'invulneravel'] for e in todos(g['events'])
                       for a in e.get('actions') or [])
    roda(migra, ja, 't223')
