"""Tarefa 302: no Juízo os buracos não somem e reaparecem no centro: os buracos de fundo (buraco_negro_x/y, buraco_branco_x/y)
são os que viajam até o lugar do Juízo (juizo_negro_dx/dy, juizo_branco_dx/dy), crescendo do tamanho de fundo até o cheio.
Posição = fundo + (destino - fundo) * progresso (o mesmo progresso de t285: t^juizo_buraco_curva). juizo_buraco_origem deixa
de ser usada. juizo_buraco_tam_ini 0.15 -> 0.35 (só se ainda for 0.15): o tamanho de partida fica perto do buraco de fundo.
Rodar uma vez:  python3 tools/t302_juizo_puxa_buracos_de_fundo.py
"""
import json
from gd_mig import *

FUNDO = {'negro': ('buraco_negro_x', 'buraco_negro_y'), 'branco': ('buraco_branco_x', 'buraco_branco_y')}


def migra(d):
    for v in objeto(d, 'deus')['variables']:
        if v['name'] == 'juizo_buraco_tam_ini' and v['value'] == 0.15:
            v['value'] = 0.35
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    n = 0
    for e in todos(j['events']):
        for a in e.get('actions', []):
            p = a['parameters']
            for q, (fx, fy) in FUNDO.items():
                for eixo, f in (('x', fx), ('y', fy)):
                    if p[:3] == ['deus', f'juizo_{q}_o{eixo}', '='] and 'juizo_buraco_origem' in p[3]:
                        p[3] = f'deus.{f} + (deus.juizo_{q}_d{eixo} - deus.{f}) * deus.juizo_{q}_e'
                        n += 1
    assert n == 4, n


if __name__ == '__main__':
    roda(migra, lambda d: 'deus.buraco_negro_x + (deus.juizo_negro_dx' in json.dumps(d['layouts']) or 'deus.buraco_negro_x + (deus.juizo_negro_dx' in json.dumps(d.get('externalEvents', [])), 't302')
