"""Tarefa 229: balanceamento a partir da revisão.

1. Chefe do Inferno: a instância do demonio_chefe na cena Inferno tinha vida sobrescrita para 1251 (max_vida 2500):
   começava com meia vida e já entrava na fúria no primeiro tiro. Sai a sobrescrita (fica a vida do objeto).
2. Mundos de depois mais difíceis: cutulu.vida_chefe_mult 3 -> 4, ofanim.guardiao_vida_mult 15 -> 20, anjos do
   Paraíso (querubim, serafim, roda_anjo) vida/max_vida 60 -> 90, querubim.flecha_dano 14 -> 18, serafim.luz_dano
   12 -> 16; upgrades mais fracos: pato.upg_dano 0.2 -> 0.15 e pato.upg_cadencia 0.85 -> 0.9 (e os textos da loja).
3. Armas: sniper.dano 95 -> 125 (mata um inimigo comum de um tiro), minigun.dano 7 -> 8, mp5.dano 8 -> 9.
4. Placar: placar.pts_ida_hub 0 -> 200 e placar.pts_morte 500 -> 1000 (mesmos números em servidor/src/regras.js);
   inimigos invocados (moscas do cutulu, canalizador de Deus) não contam abate nem pontos: variável invocada em todo
   objeto do grupo Inimigo (verdadeira no canalizador, que só nasce invocado) e condição no evento que soma os abates.
5. Diabinho: roubava de pato.moedas (contador da cena, não a carteira) e soltava o roubado como quantidade de moedas
   sorteadas (~27 cada), então matá-lo dava lucro. Agora rouba diabinho.roubo_moedas (50) de moedas_total e, morto,
   solta uma moeda com exatamente o valor roubado. Sai diabinho.roubo_max.
Cada número só muda se ainda estiver no valor de antes (se o usuário mudou no GDevelop, fica o dele).
Rodar uma vez:  python3 tools/t229_balanceamento.py
"""
import uuid
from gd_mig import *

MUDA = [  # (objeto, variável, antes, depois)
    ('cutulu', 'vida_chefe_mult', 3, 4), ('ofanim', 'guardiao_vida_mult', 15, 20),
    ('querubim', 'vida', 60, 90), ('querubim', 'max_vida', 60, 90), ('serafim', 'vida', 60, 90), ('serafim', 'max_vida', 60, 90),
    ('roda_anjo', 'vida', 60, 90), ('roda_anjo', 'max_vida', 60, 90),
    ('querubim', 'flecha_dano', 14, 18), ('serafim', 'luz_dano', 12, 16),
    ('pato', 'upg_dano', 0.2, 0.15), ('pato', 'upg_cadencia', 0.85, 0.9),
    ('sniper', 'dano', 95, 125), ('minigun', 'dano', 7, 8), ('mp5', 'dano', 8, 9),
]
PLACAR = [('pts_ida_hub', 0, 200), ('pts_morte', 500, 1000)]
DESC = {'dano': ('+20% de dano por nivel', '+15% de dano por nivel'),
        'cadencia': ('-15% de espera entre tiros e -20% de recarga', '-10% de espera entre tiros e -20% de recarga')}
ROUBO_MOEDAS = 50


def u():
    return str(uuid.uuid4())


def ovar(o, nome):
    return next((v for v in o['variables'] if v['name'] == nome), None)


def migra(d):
    # 1. chefe do Inferno
    inf = next(l for l in d['layouts'] if l['name'] == 'Inferno')
    (ch,) = [i for i in inf['instances'] if i['name'] == 'demonio_chefe']
    antes = len(ch['initialVariables'])
    ch['initialVariables'] = [v for v in ch['initialVariables'] if not (v['name'] == 'vida' and v.get('value') == 1251)]
    assert len(ch['initialVariables']) == antes - 1

    # 2 e 3. números
    for obj, nome, velho, novo in MUDA:
        v = ovar(objeto(d, obj), nome)
        assert v is not None, (obj, nome)
        if v['value'] == velho:
            v['value'] = novo
    cat = next(v for v in d['variables'] if v['name'] == 'loja_catalogo')
    for item in cat['children']:
        f = {x['name']: x for x in item['children']}
        if f['id']['value'] in DESC and f['descricao']['value'] == DESC[f['id']['value']][0]:
            f['descricao']['value'] = DESC[f['id']['value']][1]

    # 4. placar
    pl = {c['name']: c for c in next(v for v in d['variables'] if v['name'] == 'placar')['children']}
    for nome, velho, novo in PLACAR:
        if pl[nome]['value'] == velho:
            pl[nome]['value'] = novo
    grupo = next(g for g in d['objectsGroups'] if g['name'] == 'Inimigo')
    for o in grupo['objects']:
        ob = objeto(d, o['name'])
        if ob is not None and ovar(ob, 'invocada') is None:
            ob['variables'].append({'name': 'invocada', 'persistentUuid': u(), 'type': 'boolean', 'value': o['name'] == 'canalizador'})
    conta = folha(d, 'Combate')['events'][6]['events'][0]['events'][2]
    assert conta['actions'][0]['parameters'][:3] == ['corrida.abates', '+', '1']
    conta['conditions'].append(X('BooleanObjectVariable', 'Inimigo', 'invocada', 'False', ''))

    # 5. diabinho
    db = objeto(d, 'diabinho')
    db['variables'] = [v for v in db['variables'] if v['name'] != 'roubo_max']
    db['variables'].append({'name': 'roubo_moedas', 'persistentUuid': u(), 'type': 'number', 'value': ROUBO_MOEDAS})
    evs = folha(d, 'InimigosInferno')['events'][6]['events']
    rouba = evs[1]
    assert rouba['actions'][0]['parameters'][:3] == ['diabinho', 'roubadas', '=']
    rouba['conditions'] = [c for c in rouba['conditions'] if c['parameters'][:2] != ['pato', 'moedas']]
    rouba['conditions'].append(X('NumberVariable', 'moedas_total', '>', '0'))
    acoes = [a for a in rouba['actions'] if a['parameters'][:2] not in (['pato', 'moedas'], ['diabinho', 'qtd_moedas'])]
    assert len(acoes) == len(rouba['actions']) - 2
    acoes[0] = X('SetNumberObjectVariable', 'diabinho', 'roubadas', '=', 'min(moedas_total, diabinho.roubo_moedas)')
    acoes.insert(1, X('SetNumberVariable', 'moedas_total', '-', 'diabinho.roubadas'))
    rouba['actions'] = acoes
    devolve = {'type': 'BuiltinCommonInstructions::ForEach', 'object': 'diabinho',
               'conditions': [X('BooleanObjectVariable', 'diabinho', 'morto', 'True', ''), X('NumberObjectVariable', 'diabinho', 'roubadas', '>', '0')],
               'actions': [X('Create', '', 'moeda', 'diabinho.CenterX()', 'diabinho.CenterY()', ''),
                           X('ScalableCapability::ScalableBehavior::SetValue', 'moeda', 'Scale', '=', 'moeda.escala'),
                           X('SetXY', 'moeda', '=', 'diabinho.CenterX() - moeda.Width() / 2', '=', 'diabinho.CenterY() - moeda.Height() / 2'),
                           X('SetNumberObjectVariable', 'moeda', 'vx', '=', 'RandomInRange(-moeda.espalha_x, moeda.espalha_x)'),
                           X('SetNumberObjectVariable', 'moeda', 'vy', '=', 'RandomInRange(-moeda.lanca_max, -moeda.lanca_min)'),
                           X('ResetObjectTimer', 'moeda', '"vida"'),
                           X('SetNumberObjectVariable', 'moeda', 'valor', '=', 'diabinho.roubadas'),
                           X('SetNumberObjectVariable', 'moeda', 'mult', '=', '1'),
                           X('SetNumberObjectVariable', 'diabinho', 'roubadas', '=', '0')]}
    evs.insert(2, devolve)
    assert 'roubo_max' not in json.dumps(d)


if __name__ == '__main__':
    roda(migra, lambda d: ovar(objeto(d, 'diabinho'), 'roubo_moedas') is not None, 't229')
