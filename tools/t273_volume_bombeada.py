"""Tarefa 273: bombeada da doze mais baixa.
O som da bombeada (som_doze_pump.wav, depois de cada tiro da doze) tocava com volume 100, mais alto que o próprio tiro
(80). Passa a 50. Número direto no evento, a pedido do usuário (sem variável).
Rodar uma vez:  python3 tools/t273_volume_bombeada.py
"""
from gd_mig import *


def bombeadas(d):
    return [a for e in todos(folha(d, 'Jogador')['events']) for a in e.get('actions', [])
            if a['type']['value'] == 'PlaySoundOnChannel' and a['parameters'][1] == 'som_doze_pump.wav']


def migra(d):
    (a,) = bombeadas(d)
    assert a['parameters'][4] == '100', a['parameters']
    a['parameters'][4] = '50'


if __name__ == '__main__':
    roda(migra, lambda d: bombeadas(d)[0]['parameters'][4] != '100', 't273')
