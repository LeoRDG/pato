"""Tarefa 238: o empurrão dos tiros travava inimigos com cadência alta.
Cada tiro que acertava um Terrestre ou Voador o punha no estado "dano" (parado, 0,2 s) e empurrava; com arma rápida o
inimigo vivia atordoado e nunca andava nem atacava. Agora, depois de um atordoamento, o inimigo fica atordoa_espera
segundos (global, 1.0) sem poder ser atordoado nem empurrado de novo (o dano continua normal). Cada inimigo guarda em
atordoa_livre o instante (TimeFromStart) em que pode ser atordoado outra vez. O empurrão do Voador, que vinha a cada
acerto, passa para dentro do atordoamento.
Rodar uma vez:  python3 tools/t238_atordoamento_com_espera.py
"""
import uuid
from gd_mig import *

ESPERA = 1.0


def migra(d):
    d['variables'].append({'name': 'atordoa_espera', 'persistentUuid': str(uuid.uuid4()), 'type': 'number', 'value': ESPERA})
    grupo = next(g for g in d['objectsGroups'] if g['name'] == 'Inimigo')
    for o in grupo['objects']:
        ob = objeto(d, o['name'])
        if ob is not None and not any(v['name'] == 'atordoa_livre' for v in ob['variables']):
            ob['variables'].append({'name': 'atordoa_livre', 'persistentUuid': str(uuid.uuid4()), 'type': 'number', 'value': 0})

    I = folha(d, 'Inimigos')['events']
    for idx, G in ((5, 'Terrestre'), (8, 'Voador')):
        acerto = I[idx]['events'][0]['events'][0]
        assert acerto['conditions'][0]['parameters'][:3] == [G, 'acertado', 'True']
        atord = acerto['events'][0]
        assert atord['actions'][0]['parameters'][:3] == [G, 'estado', '=']
        atord['conditions'].append(X('BuiltinCommonInstructions::CompareNumbers', 'TimeFromStart()', '>=', f'{G}.atordoa_livre'))
        atord['actions'].append(X('SetNumberObjectVariable', G, 'atordoa_livre', '=',
                                  f'TimeFromStart() + {G}.dano_duracao + GlobalVariable(atordoa_espera)'))
        if G == 'Voador':
            (empurra,) = [a for a in acerto['actions'] if a['type']['value'] == 'SetX']
            acerto['actions'].remove(empurra)
            atord['actions'].insert(0, empurra)


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'atordoa_espera' for v in d['variables']), 't238')
