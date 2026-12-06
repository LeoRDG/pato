"""Tarefa 284: moedas que caem onde o pato não alcança (lava, fundo do Purgatório e do Paraíso) voam até ele; moedas também pousam nas pontes.
- Resgate: a moeda é "perdida" se tocar a lava ou ficar mais de moeda.resgate_dy px abaixo do pato. Aí ganha resgatando = True,
  o tempo de vida é zerado e ela voa até o pato (a cada segundo anda moeda.resgate_k vezes a distância que falta) e é coletada no toque.
  Moedas das pontes do chefe (alvo_ponte) ficam de fora.
- Pontes: grupo de objetos Ponte (as quatro tiles_*_ponte); a moeda quica nelas como no Terreno, só quando está descendo.
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t284_moeda_resgate.py
"""
from gd_mig import *

ids = Ids('t284')
PONTES = ['tiles_inferno_ponte', 'tiles_inferno_escuro_ponte', 'tiles_ceu_ponte', 'tiles_purgatorio_ponte']
VARS = [('resgate_dy', 700), ('resgate_k', 4), ('resgatando', False)]


def migra(d):
    poe_vars(ids, objeto(d, 'moeda')['variables'], 'moeda', VARS)
    if not any(g['name'] == 'Ponte' for g in d['objectsGroups']):
        d['objectsGroups'].append({'name': 'Ponte', 'objects': [{'name': n} for n in PONTES]})

    g = acha(folha(d, 'Combate')['events'], 'Moeda')
    perdida = cada('moeda', [bol('moeda', 'resgatando', False), bol('moeda', 'alvo_ponte', False)], [
        setb('moeda', 'resgatando', True), setb('moeda', 'parada', True), zera('moeda', 'vida'),
        X('OpacityCapability::OpacityBehavior::SetValue', 'moeda', 'Opacity', '=', '255'),
    ])
    # "ou": lava ou fundo
    lava = cada('moeda', [bol('moeda', 'resgatando', False), bol('moeda', 'alvo_ponte', False),
                          X('CollisionNP', 'moeda', 'lava', '', '', '')], perdida['actions'])
    fundo = cada('moeda', [bol('moeda', 'resgatando', False), bol('moeda', 'alvo_ponte', False),
                           cmp('moeda.Y()', '>', 'pato.Y() + moeda.resgate_dy')], perdida['actions'])
    voa = cada('moeda', [bol('moeda', 'resgatando', True)], [
        X('SetX', 'moeda', '+', '(pato.CenterX() - moeda.CenterX()) * moeda.resgate_k * TimeDelta()'),
        X('SetY', 'moeda', '+', '(pato.CenterY() - moeda.CenterY()) * moeda.resgate_k * TimeDelta()'),
    ])
    ponte = ev([bol('moeda', 'parada', False), num('moeda', 'vy', '>', '0'), X('CollisionNP', 'moeda', 'Ponte', '', '', '')], [
        X('SeparateFromObjects', 'moeda', 'Ponte', ''),
        setn('moeda', 'vy', '*', '-moeda.quique'), setn('moeda', 'vx', '*', 'moeda.atrito_x'),
    ], [ev([num('moeda', 'vy', '>', '-moeda.parada_vy')], [setb('moeda', 'parada', True)])])
    fis = acha(g['events'], 'Física')['events']
    # a moeda perdida sai da gravidade e do Terreno no mesmo quadro; a ponte entra logo depois da colisão com o Terreno
    i = next(k for k, e in enumerate(fis) if any(c['type']['value'] == 'CollisionNP' and c['parameters'][:2] == ['moeda', 'Terreno'] for c in e.get('conditions', [])))
    fis.insert(i + 1, ponte)
    fis[0:0] = [lava, fundo, voa]


def ja_aplicada(d):
    return any(v['name'] == 'resgate_dy' for v in objeto(d, 'moeda')['variables'])


if __name__ == '__main__':
    roda(migra, ja_aplicada, 't284')
