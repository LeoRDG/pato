"""Tarefa 300: tira o marrom do buraco negro (anel de fótons e disco de acreção com halo), sem apagar o código: no shader da lente
essas partes ficam comentadas (/* ... */ e //), é só descomentar para voltarem. A lente, a sombra e o resto do branco continuam.
Rodar uma vez:  python3 tools/t300_comenta_marrom_do_negro.py
"""
import json
from gd_mig import *

ANEL = '    luz += anelCor * anelForca * exp(-x * x);\\n'
INI = '    if (negroK > 0.0) {\\n'
FIM = '    luz *= negroK;\\n'


def migra(d):
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    (js,) = [e for e in j['events'] if e.get('type') == 'BuiltinCommonInstructions::JsCode']
    lista = isinstance(js['inlineCode'], list)
    c = '\n'.join(js['inlineCode']) if lista else js['inlineCode']
    assert c.count(ANEL) == 1 and c.count(INI) == 1 and c.count(FIM) == 1
    c = c.replace(ANEL, '    // (comentado, t300) ' + ANEL.strip() + '\\n')
    c = c.replace(INI, '    /* (comentado, t300) disco de acreção e halo do negro\\n' + INI)
    c = c.replace(FIM, '    */\\n' + FIM)
    js['inlineCode'] = c.split('\n') if lista else c


if __name__ == '__main__':
    roda(migra, lambda d: '(comentado, t300)' in json.dumps(acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')['events']), 't300')
