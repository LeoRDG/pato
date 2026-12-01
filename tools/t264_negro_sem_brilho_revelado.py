"""Tarefa 264: o buraco negro não acende quando o feixe passa por ele.
Ao ser revelado, o contorno do disco desenhado (juizo_negro, cor juizo_horizonte_cor) ia a opacidade cheia
(juizo_negro_k = max(juizo_negro_resto, clarão)) e engrossava com o clarão, e ficava aceso até o fim do golpe. A
aparência do buraco agora é do shader (t262/t263), então o contorno do desenho sai: opacidade 0. O som do horizonte
e o resto do golpe continuam iguais.
Rodar uma vez:  python3 tools/t264_negro_sem_brilho_revelado.py
"""
from gd_mig import *


def contorno(d):
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    (a,) = [a for e in todos(j['events']) for a in e.get('actions', [])
            if a['type']['value'] == 'PrimitiveDrawing::OutlineOpacity' and a['parameters'][0] == 'juizo_negro']
    return a


def migra(d):
    a = contorno(d)
    assert a['parameters'][2] == 'deus.juizo_buraco_op * deus.juizo_negro_k', a['parameters'][2]
    a['parameters'][2] = '0'


if __name__ == '__main__':
    roda(migra, lambda d: contorno(d)['parameters'][2] == '0', 't264')
