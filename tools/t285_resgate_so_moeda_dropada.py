"""Tarefa 285: o resgate das moedas (t284) só vale para moedas soltas por inimigos. As moedas colocadas nas fases estavam abaixo do
pato ao entrar e voavam todas até ele. Nova variável da moeda: dropada (False); vira True onde o inimigo solta a moeda (morte do
inimigo e diabinho ladrão). Os eventos de resgate por lava e por fundo passam a exigir dropada = True.
Rodar uma vez:  python3 tools/t285_resgate_so_moeda_dropada.py
"""
from gd_mig import *

ids = Ids('t285')


def migra(d):
    poe_vars(ids, objeto(d, 'moeda')['variables'], 'moeda', [('dropada', False)])
    alvos = 0
    for ext in d['externalEvents']:
        for e in todos(ext['events']):
            a = e.get('actions') or []
            for i, x in enumerate(a):
                if x['type']['value'] == 'Create' and x['parameters'][1] == 'moeda':
                    a.insert(i + 1, setb('moeda', 'dropada', True))
                    alvos += 1
                    break
    assert alvos == 2, alvos
    g = acha(folha(d, 'Combate')['events'], 'Física')
    n = 0
    for e in g['events']:
        c = e.get('conditions') or []
        if any(x['parameters'][:2] == ['moeda', 'resgatando'] and x['parameters'][2] == 'False' for x in c) \
                and not any(x['parameters'][:2] == ['moeda', 'dropada'] for x in c):
            c.append(bol('moeda', 'dropada', True))
            n += 1
    assert n == 2, n


def ja_aplicada(d):
    return any(v['name'] == 'dropada' for v in objeto(d, 'moeda')['variables'])


if __name__ == '__main__':
    roda(migra, ja_aplicada, 't285')
