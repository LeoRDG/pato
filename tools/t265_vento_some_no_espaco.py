"""Tarefa 265: os riscos de vento da subida (vento_subida) somem no espaço.
O fluxo do emissor vira vento_fluxo (60, o valor que ele já tinha) vezes (1 - opacidade do bg_espaco / opacidade_max):
no céu claro é o mesmo de antes, vai diminuindo conforme o céu vira espaço e é 0 no espaço cheio; os riscos que já
estão no ar terminam a vida curta deles. As asas do pato continuam batendo.
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t265_vento_some_no_espaco.py
"""
from gd_mig import *

ids = Ids('t265')
FLUXO = 'vento_fluxo * (1 - bg_espaco.Opacity() / bg_espaco.opacidade_max)'


def grupo(d):
    return acha(cena(d, 'Paraiso')['events'], 'Vento da subida')


def migra(d):
    poe_vars(ids, cena(d, 'Paraiso')['variables'], 'Paraiso', [('vento_fluxo', 60)])
    g = grupo(d)
    (segue,) = [e for e in g['events'] if any(a['type']['value'] == 'SetXY' and a['parameters'][0] == 'vento_subida'
                                              for a in e.get('actions', []))]
    g['events'].insert(g['events'].index(segue) + 1, ev(
        [cbol('luta', True), X('SceneInstancesCount', '', 'bg_espaco', '>', '0')],
        [X('ParticleSystem::SetFlow', 'vento_subida', '=', FLUXO)]))


if __name__ == '__main__':
    roda(migra, lambda d: FLUXO in json.dumps(grupo(d)), 't265')
