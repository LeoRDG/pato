"""Tarefa 287: buracos negro e branco sempre ao fundo, distantes, com gravidade de verdade sobre as estrelas.
- Dois buracos fixos na tela (buraco_negro_x/y, buraco_branco_x/y, em relação ao centro da câmera), desenhados pequenos (só aparecem com o céu escuro: buraco_vis sobe de 0 a 1 a partir de estrela_ceu_k = buraco_ceu_min; de dia não aparecem) num
  desenho novo (buraco_fundo) na camada Estrelas (que tem bloom), atrás das estrelas. Somem (e a física para) enquanto o Juízo está
  ativo: nele os buracos grandes vêm de longe (t285).
(Condições por estrela só com comparação de variável do objeto: uma expressão com estrela.x_ olha só a primeira.)
- Gravidade (estado "grav" da estrela): uma estrela que passa a menos de buraco_alcance do negro é capturada, com a velocidade que ela
  já tinha na tela (a da rolagem do fundo), e daí a aceleração é a newtoniana, a = buraco_g * d / (|d|² + buraco_soft²)^1.5 (massa
  suavizada), integrada a cada quadro (Euler semi-implícito, velocidade limitada a buraco_vmax). Ela pode passar de raspão (a gravidade
  curva a trajetória e a solta), orbitar ou cair. Apaga com a distância ao horizonte (buraco_fade) e some ao chegar a buraco_horizonte.
- Estado "dentro": fica escondida por buraco_dentro_min a max segundos.
- Estado "jato": sai da borda do buraco branco em direção sorteada, com velocidade de buraco_jato_min a max, freada por
  buraco_jato_atrito (exponencial) e reaparecendo em buraco_jato_fade s; quando passa abaixo de buraco_jato_pouso volta a ser uma
  estrela comum, com a casa (hx, hy) recalculada para ficar onde está (a rolagem do fundo continua dali).
- Uma estrela presa por mais de buraco_ttl s ou a mais de buraco_alcance * buraco_solta do negro também volta a ser comum.
- No começo do Juízo todas voltam a ser comuns antes de serem sugadas.
Só adiciona variáveis; as que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t287_buracos_de_fundo_com_gravidade.py
"""
import copy
from gd_mig import *

ids = Ids('t287')
D = 'deus'
VARS_DEUS = [('buraco_g', 19000000), ('buraco_soft', 24), ('buraco_alcance', 480), ('buraco_solta', 1.6), ('buraco_horizonte', 26),
             ('buraco_fade', 90), ('buraco_vmax', 2400), ('buraco_dt_min', 0.001), ('buraco_ceu_min', 0.25), ('buraco_vis', 0), ('buraco_op', 255), ('buraco_ttl', 14),
             ('buraco_dentro_min', 0.15), ('buraco_dentro_max', 0.9),
             ('buraco_jato_min', 350), ('buraco_jato_max', 900), ('buraco_jato_atrito', 1.4), ('buraco_jato_pouso', 60), ('buraco_jato_fade', 0.35),
             ('buraco_negro_x', -640), ('buraco_negro_y', 170), ('buraco_branco_x', 620), ('buraco_branco_y', -220),
             ('buraco_branco_raio', 22), ('buraco_anel_cor', '255;185;110'), ('buraco_anel_esp', 2), ('buraco_anel_k', 1.8),
             ('buraco_anel_op', 120), ('buraco_halo_k', 2.4), ('buraco_halo_op', 70), ('buraco_cor_branco', '255;255;255')]
VARS_ESTRELA = [('gvx', 0), ('gvy', 0), ('tt', 0), ('espera', 0), ('gang', 0), ('py_', 0), ('gdx', 0), ('gdy', 0), ('gr', 0)]
NX, NY = 'deus.buraco_negro_x', 'deus.buraco_negro_y'
WX, WY = 'deus.buraco_branco_x', 'deus.buraco_branco_y'
DT = 'TimeDelta()'
PD = 'PrimitiveDrawing::'
B = 'buraco_fundo'
ROLA = ('(luta_y0 - CameraCenterY("", 0)) * deus.estrela_parallax * (deus.estrela_prof_longe + '
        '(deus.estrela_prof_perto - deus.estrela_prof_longe) * estrela.prof)')
SEM_JUIZO = [X('SceneInstancesCount', '', D, '>', '0'), bol(D, 'juizo_ativo', False)]


def volta_comum():
    """a estrela vira comum onde está: casa recalculada para a rolagem do fundo continuar dali."""
    return [sets('estrela', 'est', ''), setn('estrela', 'op', '=', '1'),
            setn('estrela', 'hx', '=', 'estrela.x_'), setn('estrela', 'hy', '=', f'estrela.y_ - {ROLA}')]


def migra(d):
    poe_vars(ids, objeto(d, D)['variables'], D, VARS_DEUS)
    poe_vars(ids, objeto(d, 'estrela')['variables'], 'estrela', VARS_ESTRELA)
    if not any(o['name'] == B for o in d['objects']):
        o = copy.deepcopy(objeto(d, 'juizo_particulas'))
        o['name'] = B
        o['persistentUuid'] = ids('obj')
        d['objects'].append(o)

    g = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')
    evs = g['events']
    (casa,) = [e for e in evs if any(a['parameters'][:3] == ['estrela', 'x_', '='] for a in e.get('actions', []))
               and any(c['parameters'][:3] == ['estrela', 'est', '!='] for c in e.get('conditions', []))]
    casa['conditions'] += [txt('estrela', 'est', e_, '!=') for e_ in ('grav', 'dentro', 'jato')]

    novos = []
    # cria o desenho dos buracos uma vez
    novos.append(ev([X('SceneInstancesCount', '', D, '>', '0'), X('SceneInstancesCount', '', B, '=', '0')],
                    [X('Create', '', B, '0', '0', '"Estrelas"'), X('ChangePlan', B, '=', 'deus.estrela_z - 1')]))
    # captura (a distância vai para uma variável da estrela: só comparação de variável do objeto filtra estrela por estrela)
    novos.append(ev(SEM_JUIZO + [txt('estrela', 'est', '')],
                    [setn('estrela', 'gr', '=', f'sqrt(pow(estrela.x_ - {NX}, 2) + pow(estrela.y_ - {NY}, 2))')],
                    [ev([num('estrela', 'gr', '<', 'deus.buraco_alcance')],
                        [sets('estrela', 'est', 'grav'), setn('estrela', 'gvx', '=', '0'),
                         setn('estrela', 'gvy', '=', f'clamp((estrela.y_ - estrela.py_) / max({DT}, deus.buraco_dt_min), -deus.buraco_vmax, deus.buraco_vmax)'),
                         setn('estrela', 'tt', '=', '0')])]))
    # gravidade
    grav = ev([X('SceneInstancesCount', '', D, '>', '0'), txt('estrela', 'est', 'grav')],
              [setn('estrela', 'gdx', '=', f'{NX} - estrela.x_'), setn('estrela', 'gdy', '=', f'{NY} - estrela.y_'),
               setn('estrela', 'gr', '=', 'pow(estrela.gdx, 2) + pow(estrela.gdy, 2) + pow(deus.buraco_soft, 2)'),
               setn('estrela', 'gvx', '+', f'deus.buraco_g * estrela.gdx / (estrela.gr * sqrt(estrela.gr)) * {DT}'),
               setn('estrela', 'gvy', '+', f'deus.buraco_g * estrela.gdy / (estrela.gr * sqrt(estrela.gr)) * {DT}'),
               setn('estrela', 'gvx', '=', 'clamp(estrela.gvx, -deus.buraco_vmax, deus.buraco_vmax)'),
               setn('estrela', 'gvy', '=', 'clamp(estrela.gvy, -deus.buraco_vmax, deus.buraco_vmax)'),
               setn('estrela', 'x_', '+', f'estrela.gvx * {DT}'), setn('estrela', 'y_', '+', f'estrela.gvy * {DT}'),
               setn('estrela', 'tt', '+', DT),
               setn('estrela', 'gr', '=', f'sqrt(pow({NX} - estrela.x_, 2) + pow({NY} - estrela.y_, 2))'),
               setn('estrela', 'op', '=', 'clamp((estrela.gr - deus.buraco_horizonte) / deus.buraco_fade, 0, 1)')],
              [ev([num('estrela', 'gr', '<', 'deus.buraco_horizonte')],
                  [sets('estrela', 'est', 'dentro'), setn('estrela', 'op', '=', '0'),
                   setn('estrela', 'espera', '=', 'RandomFloatInRange(deus.buraco_dentro_min, deus.buraco_dentro_max)')]),
               ev([txt('estrela', 'est', 'grav'),
                   X('BuiltinCommonInstructions::Or', *[]) | {'subInstructions': [num('estrela', 'gr', '>', 'deus.buraco_alcance * deus.buraco_solta'),
                                                                                    num('estrela', 'tt', '>', 'deus.buraco_ttl')]}],
                  volta_comum())])
    novos.append(grav)
    # dentro do buraco
    novos.append(ev([X('SceneInstancesCount', '', D, '>', '0'), txt('estrela', 'est', 'dentro')],
                    [setn('estrela', 'espera', '-', DT), setn('estrela', 'op', '=', '0')],
                    [ev([num('estrela', 'espera', '<=', '0')],
                        [sets('estrela', 'est', 'jato'), setn('estrela', 'gang', '=', 'RandomFloatInRange(0, 360)'),
                         setn('estrela', 'gdx', '=', 'RandomFloatInRange(deus.buraco_jato_min, deus.buraco_jato_max)'),
                         setn('estrela', 'gvx', '=', 'cos(ToRad(estrela.gang)) * estrela.gdx'),
                         setn('estrela', 'gvy', '=', 'sin(ToRad(estrela.gang)) * estrela.gdx'),
                         setn('estrela', 'x_', '=', f'{WX} + cos(ToRad(estrela.gang)) * deus.buraco_branco_raio'),
                         setn('estrela', 'y_', '=', f'{WY} + sin(ToRad(estrela.gang)) * deus.buraco_branco_raio')])]))
    # jato do buraco branco
    novos.append(ev([X('SceneInstancesCount', '', D, '>', '0'), txt('estrela', 'est', 'jato')],
                    [setn('estrela', 'gvx', '-', f'estrela.gvx * min(1, deus.buraco_jato_atrito * {DT})'),
                     setn('estrela', 'gvy', '-', f'estrela.gvy * min(1, deus.buraco_jato_atrito * {DT})'),
                     setn('estrela', 'x_', '+', f'estrela.gvx * {DT}'), setn('estrela', 'y_', '+', f'estrela.gvy * {DT}'),
                     setn('estrela', 'op', '=', f'min(1, estrela.op + {DT} / deus.buraco_jato_fade)'),
                     setn('estrela', 'gr', '=', 'sqrt(pow(estrela.gvx, 2) + pow(estrela.gvy, 2))')],
                    [ev([num('estrela', 'gr', '<', 'deus.buraco_jato_pouso')], volta_comum())]))
    # o Juízo chama todas de volta antes de sugá-las
    novos.append(ev([X('SceneInstancesCount', '', D, '>', '0'), bol(D, 'juizo_ativo', True),
                     X('BuiltinCommonInstructions::Or', *[]) | {'subInstructions': [txt('estrela', 'est', 'grav'), txt('estrela', 'est', 'dentro'), txt('estrela', 'est', 'jato')]}],
                    volta_comum()))
    # memória da posição do quadro anterior (para a velocidade na captura)
    novos.append(ev([X('SceneInstancesCount', '', D, '>', '0')], [setn('estrela', 'py_', '=', 'estrela.y_')]))
    # os buracos
    cx, cy = 'CameraCenterX("Estrelas", 0)', 'CameraCenterY("Estrelas", 0)'
    novos.append(ev(SEM_JUIZO, [
        setn(D, 'buraco_vis', '=', 'clamp((deus.estrela_ceu_k - deus.buraco_ceu_min) / (1 - deus.buraco_ceu_min), 0, 1)'),
        X(PD + 'FillColor', B, '"0;0;0"'), X(PD + 'FillOpacity', B, '=', 'deus.buraco_op * deus.buraco_vis'),
        X(PD + 'OutlineColor', B, 'deus.buraco_anel_cor'), X(PD + 'OutlineSize', B, '=', 'deus.buraco_anel_esp'),
        X(PD + 'OutlineOpacity', B, '=', 'deus.buraco_anel_op * deus.buraco_vis'),
        X(PD + 'Circle', B, f'{cx} + {NX}', f'{cy} + {NY}', 'deus.buraco_horizonte'),
        X(PD + 'FillOpacity', B, '=', '0'),
        X(PD + 'Circle', B, f'{cx} + {NX}', f'{cy} + {NY}', 'deus.buraco_horizonte * deus.buraco_anel_k'),
        X(PD + 'OutlineSize', B, '=', '0'), X(PD + 'OutlineOpacity', B, '=', '0'),
        X(PD + 'FillColor', B, 'deus.buraco_cor_branco'),
        X(PD + 'FillOpacity', B, '=', 'deus.buraco_halo_op * deus.buraco_vis'),
        X(PD + 'Circle', B, f'{cx} + {WX}', f'{cy} + {WY}', 'deus.buraco_branco_raio * deus.buraco_halo_k'),
        X(PD + 'FillOpacity', B, '=', 'deus.buraco_op * deus.buraco_vis'),
        X(PD + 'Circle', B, f'{cx} + {WX}', f'{cy} + {WY}', 'deus.buraco_branco_raio')]))
    # fica antes do desenho das estrelas (o último evento do grupo)
    i = evs.index(casa) + 1
    evs[i:i] = novos


if __name__ == '__main__':
    roda(migra, lambda d: any(o['name'] == B for o in d['objects']), 't287')
