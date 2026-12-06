"""Tarefa 305: o buraco negro também age sobre o pato e sobre o resto do mundo.
- Lente: o shader dos buracos ganha um terceiro filtro, na camada base (pato, chefe, inimigos, tiros), sem sombra, luz nem jatos
  (só a deformação), então tudo é abaulado em volta do buraco, não só as estrelas.
- Gravidade no pato (Juízo): voo_vx/vy ganham a aceleração a = juizo_pato_g * juizo_negro_e * d / (|d|^2 + juizo_pato_soft^2)^1.5
  em direção ao negro, como nas estrelas (cresce com o buraco chegando).
- Engolido: ao chegar ao raio do negro o pato não teletransporta mais de uma vez: em juizo_eng_tempo s ele é levado ao centro do negro
  encolhendo até juizo_eng_min e girando juizo_eng_giro graus (pato.eng = "dentro"), aparece no centro do branco e faz o caminho
  inverso (pato.eng = "fora": cresce e gira de volta), imune e sem controle durante os dois. Variáveis do pato: eng, eng_t, eng_x0/y0,
  eng_dx/dy/r.
- Poeira estelar mais visível: estrela_poeira_tam 0.45 -> 1.0 e estrela_poeira_brilho 0.45 -> 0.8 (só se ainda forem esses).
Rodar uma vez:  python3 tools/t305_juizo_puxa_o_pato.py
"""
import copy
import json
from gd_mig import *

CAM = 'CameraCenter{}("", 0)'
NEGRO = ('CameraCenterX("", 0) + deus.juizo_negro_ox', 'CameraCenterY("", 0) + deus.juizo_negro_oy')
BRANCO = ('CameraCenterX("", 0) + deus.juizo_branco_ox', 'CameraCenterY("", 0) + deus.juizo_branco_oy')
DT = 'TimeDelta()'
ESC = 'ScalableCapability::ScalableBehavior::SetValue'


def move(centro, escala, angulo):
    return [X('SetXY', 'pato', '=', f'{centro[0]} - pato.Width() / 2', '=', f'{centro[1]} - pato.Height() / 2'),
            X(ESC, 'pato', 'Scale', '=', escala), X('SetAngle', 'pato', '=', angulo)]


def migra(d):
    ids = Ids('t305')
    deus = objeto(d, 'deus')
    poe_vars(ids, deus['variables'], 'deus', [('juizo_pato_g', 600000000), ('juizo_pato_soft', 60), ('juizo_eng_tempo', 0.5),
                                              ('juizo_eng_giro', 720), ('juizo_eng_min', 0.05)])
    poe_vars(ids, objeto(d, 'pato')['variables'], 'pato', [('eng', ''), ('eng_t', 0), ('eng_esc', 1), ('eng_x0', 0), ('eng_y0', 0), ('eng_dx', 0), ('eng_dy', 0), ('eng_r', 0)])
    for v in deus['variables']:
        for n, a, b in (('estrela_poeira_tam', 0.45, 1.0), ('estrela_poeira_brilho', 0.45, 0.8)):
            if v['name'] == n and v['value'] == a:
                v['value'] = b

    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    evs = j['events']
    (e4,) = [e for e in evs if any(a['type']['value'] == 'SetXY' and a['parameters'][0] == 'pato' for a in e.get('actions', []))
             and any('juizo_buraco_raio' in json.dumps(c) for c in e.get('conditions', []))]
    velho = e4['actions']
    e4['conditions'].append(txt('pato', 'eng', ''))
    e4['actions'] = [sets('pato', 'eng', 'dentro'), setn('pato', 'eng_t', '=', '0'),
                     setn('pato', 'eng_esc', '=', 'pato.ScaleX()'), setn('pato', 'eng_x0', '=', 'pato.CenterX()'), setn('pato', 'eng_y0', '=', 'pato.CenterY()'),
                     setn('pato', 'voo_vx', '=', '0'), setn('pato', 'voo_vy', '=', '0'), setn('pato', 'invencivel', '=', '1')]
    # gravidade (antes do evento que engole)
    puxa = ev([bol('deus', 'juizo_ativo', True), bol('pato', 'morto', False), txt('pato', 'eng', '')],
              [setn('pato', 'eng_dx', '=', f'{NEGRO[0]} - pato.CenterX()'), setn('pato', 'eng_dy', '=', f'{NEGRO[1]} - pato.CenterY()'),
               setn('pato', 'eng_r', '=', 'pow(pato.eng_dx, 2) + pow(pato.eng_dy, 2) + pow(deus.juizo_pato_soft, 2)'),
               setn('pato', 'voo_vx', '+', f'deus.juizo_pato_g * deus.juizo_negro_e * pato.eng_dx / (pato.eng_r * sqrt(pato.eng_r)) * {DT}'),
               setn('pato', 'voo_vy', '+', f'deus.juizo_pato_g * deus.juizo_negro_e * pato.eng_dy / (pato.eng_r * sqrt(pato.eng_r)) * {DT}')])
    # entrando
    entra = ev([txt('pato', 'eng', 'dentro')],
               [setn('pato', 'eng_t', '=', f'min(1, pato.eng_t + {DT} / deus.juizo_eng_tempo)'), setn('pato', 'voo_vx', '=', '0'), setn('pato', 'voo_vy', '=', '0')]
               + move((f'pato.eng_x0 + ({NEGRO[0]} - pato.eng_x0) * pato.eng_t', f'pato.eng_y0 + ({NEGRO[1]} - pato.eng_y0) * pato.eng_t'),
                      'pato.eng_esc * (1 - (1 - deus.juizo_eng_min) * pato.eng_t)', 'pato.eng_t * deus.juizo_eng_giro'),
               [ev([num('pato', 'eng_t', '>=', '1')],
                   [a for a in velho if a['type']['value'] != 'SetXY'] + [sets('pato', 'eng', 'fora'), setn('pato', 'eng_t', '=', '0')]
                   + move(BRANCO, 'pato.eng_esc * deus.juizo_eng_min', 'deus.juizo_eng_giro'))])
    sai = ev([txt('pato', 'eng', 'fora')],
             [setn('pato', 'eng_t', '=', f'min(1, pato.eng_t + {DT} / deus.juizo_eng_tempo)'), setn('pato', 'voo_vx', '=', '0'), setn('pato', 'voo_vy', '=', '0')]
             + move(BRANCO, 'pato.eng_esc * (deus.juizo_eng_min + (1 - deus.juizo_eng_min) * pato.eng_t)', '(1 - pato.eng_t) * deus.juizo_eng_giro'),
             [ev([num('pato', 'eng_t', '>=', '1')],
                 [sets('pato', 'eng', ''), setn('pato', 'invencivel', '=', '0'), X(ESC, 'pato', 'Scale', '=', 'pato.eng_esc'), X('SetAngle', 'pato', '=', '0')])])
    i = evs.index(e4)
    evs[i:i] = [puxa]
    evs[i + 2:i + 2] = [entra, sai]

    # terceiro filtro na camada base
    (js,) = [e for e in j['events'] if e.get('type') == 'BuiltinCommonInstructions::JsCode']
    lista = isinstance(js['inlineCode'], list)
    c = '\n'.join(js['inlineCode']) if lista else js['inlineCode']
    a = 'cache.filtros = ["Fundo", "Estrelas"].map((nome, i) => {'
    assert c.count(a) == 1
    c = c.replace(a, '// t305: terceiro filtro, na camada base (pato, chefe, inimigos): só a deformação\ncache.filtros = ["Fundo", "Estrelas"].concat([""]).map((nome, i) => {')
    c = c.rstrip('\n') + '\nconst base = cache.filtros[2];\nbase.uniforms.jatoForca = 0;\nbase.uniforms.discoForca = 0;\nbase.uniforms.sombra = 0;\n'
    js['inlineCode'] = c.split('\n') if lista else c


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'juizo_pato_g' for v in objeto(d, 'deus')['variables']), 't305')
