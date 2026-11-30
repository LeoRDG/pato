"""Tarefa 245: na tela de fim de fase, a linha "ABATES (n)" passa a se chamar "KILLS (n)".
Só o texto mostrado muda; as variáveis (corrida.abates, pts_abates) e o placar continuam iguais.
Rodar uma vez:  python3 tools/t245_kills.py
"""
from gd_mig import *

ANTES = '    ["ABATES (" + F.abates + ")", F.pts_abates],'
DEPOIS = '    ["KILLS (" + F.abates + ")", F.pts_abates],'


def linhas_js(d):
    for c in d['layouts']:
        yield from todos(c['events'])
    for f in d['externalEvents']:
        yield from todos(f['events'])


def migra(d):
    n = 0
    for e in linhas_js(d):
        if e.get('type') == 'BuiltinCommonInstructions::JsCode' and ANTES in e['inlineCode']:
            e['inlineCode'] = [DEPOIS if l == ANTES else l for l in e['inlineCode']]
            n += 1
    assert n == 1, n


if __name__ == '__main__':
    roda(migra, lambda d: any(e.get('type') == 'BuiltinCommonInstructions::JsCode' and DEPOIS in e['inlineCode']
                              for e in linhas_js(d)), 't245')
