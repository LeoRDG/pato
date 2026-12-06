"""Tarefa 290: as estrelas dos buracos de fundo acabavam: depois de saírem do branco ficavam paradas ali (e a rolagem do fundo na
luta quase não traz estrelas novas), então em poucos segundos não sobrava nenhuma caindo no negro.
Agora as que saem do buraco branco são lançadas na direção do negro (com abertura de buraco_jato_espalha graus), com o arrasto
menor, e quem chega ao alcance do negro vira queda (grav) mantendo a velocidade que trazia: um ciclo contínuo branco -> negro -> branco.
Só muda valores que ainda são os da t287: buraco_jato_atrito 1.4 -> 0.35, buraco_jato_min/max 350/900 -> 600/1200.
Rodar uma vez:  python3 tools/t290_buracos_de_fundo_fluxo.py
"""
from gd_mig import *

NX, NY, WX, WY = 'deus.buraco_negro_x', 'deus.buraco_negro_y', 'deus.buraco_branco_x', 'deus.buraco_branco_y'


def migra(d):
    ids = Ids('t290')
    deus = objeto(d, 'deus')
    poe_vars(ids, deus['variables'], 'deus', [('buraco_jato_espalha', 40)])
    for v in deus['variables']:
        for nome, velho, novo in (('buraco_jato_atrito', 1.4, 0.35), ('buraco_jato_min', 350, 600), ('buraco_jato_max', 900, 1200)):
            if v['name'] == nome and v['value'] == velho:
                v['value'] = novo
    est = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')['events']
    n = 0
    for e in todos(est):
        for a in e.get('actions', []):
            if a['parameters'][:3] == ['estrela', 'gang', '='] and a['parameters'][3] == 'RandomFloatInRange(0, 360)':
                a['parameters'][3] = (f'ToDeg(atan2({NY} - {WY}, {NX} - {WX})) + RandomFloatInRange(0, 2 * deus.buraco_jato_espalha)'
                                      ' - deus.buraco_jato_espalha')
                n += 1
    assert n == 1
    (jato,) = [e for e in est if any(c['parameters'][:3] == ['estrela', 'est', '='] and c['parameters'][3] == '"jato"' for c in e.get('conditions', []))
               and any(a['parameters'][:3] == ['estrela', 'gvx', '-'] for a in e.get('actions', []))]
    novo = ev([X('SceneInstancesCount', '', 'deus', '>', '0'), bol('deus', 'juizo_ativo', False), txt('estrela', 'est', 'jato')],
              [setn('estrela', 'gdx', '=', f'sqrt(pow(estrela.x_ - {NX}, 2) + pow(estrela.y_ - {NY}, 2))')],
              [ev([num('estrela', 'gdx', '<', 'deus.buraco_alcance'), num('estrela', 'op', '>=', '1')],
                  [sets('estrela', 'est', 'grav'), setn('estrela', 'tt', '=', '0')])])
    est.insert(est.index(jato), novo)  # antes de o jato apagar o gr dela


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'buraco_jato_espalha' for v in objeto(d, 'deus')['variables']), 't290')
