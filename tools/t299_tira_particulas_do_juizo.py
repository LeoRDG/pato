"""Tarefa 299: tira o efeito de partículas em espiral dos buracos do Juízo (t286, o "redemoinho"), que não era o que se queria.
Remove o desenho juizo_particulas, os eventos que o desenham e as variáveis juizo_part_* do Deus.
Rodar uma vez:  python3 tools/t299_tira_particulas_do_juizo.py
"""
import json
from gd_mig import *


def migra(d):
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')

    def limpa(evs):
        for e in list(evs):
            if e.get('events'):
                limpa(e['events'])
            acts = e.get('actions', [])
            if acts and all('juizo_particulas' in json.dumps(a) or a['parameters'][:2] == ['deus', 'juizo_pi'] for a in acts):
                evs.remove(e)
                continue
            e['actions'] = [a for a in acts if 'juizo_particulas' not in json.dumps(a)]

    limpa(j['events'])
    for lay in d['layouts']:  # os Delete da morte e do fim do golpe fora do grupo do Juízo
        limpa(lay['events'])
    assert 'juizo_particulas' not in json.dumps(d['layouts'])
    d['objects'] = [o for o in d['objects'] if o['name'] != 'juizo_particulas']
    deus = objeto(d, 'deus')
    deus['variables'] = [v for v in deus['variables'] if not v['name'].startswith('juizo_part_') and v['name'] != 'juizo_pi']


if __name__ == '__main__':
    roda(migra, lambda d: not any(o['name'] == 'juizo_particulas' for o in d['objects']), 't299')
