"""Tarefa 319: na rajada da fúria o demônio chefe ficava preso num único quadro da animação "explosao" (rajada_quadro).
Agora alterna entre rajada_quadro_a (8) e rajada_quadro (9, valor que já existia), trocando a cada rajada_quadro_tempo (0.08 s),
como a queda já faz. Rodar uma vez:  python3 tools/t319_rajada_dois_quadros.py
"""
from gd_mig import *


def migra(d):
    ids = Ids('t319')
    poe_vars(ids, objeto(d, 'demonio_chefe')['variables'], 'demonio_chefe', [('rajada_quadro_a', 8), ('rajada_quadro_tempo', 0.08)])
    achados = [a for e in todos(folha(d, 'CenarioInferno')['events'] if False else [x for f in d['externalEvents'] for x in f['events']])
               for a in e.get('actions', [])
               if a['type']['value'] == 'ChangeSprite' and a['parameters'][-1] == 'demonio_chefe.rajada_quadro']
    assert len(achados) == 1, len(achados)
    achados[0]['parameters'][-1] = ('demonio_chefe.rajada_quadro_a + mod(floor(demonio_chefe.ObjectTimerElapsedTime("rajada") / demonio_chefe.rajada_quadro_tempo), 2)'
                                    ' * (demonio_chefe.rajada_quadro - demonio_chefe.rajada_quadro_a)')


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'rajada_quadro_a' for v in objeto(d, 'demonio_chefe')['variables']), 't319')
