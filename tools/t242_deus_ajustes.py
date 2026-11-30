"""Tarefa 242: ajustes na luta com Deus.
1. Juízo: o feixe varre os 180 graus mais rápido: juizo_varrer 3.5 -> 2.3 s.
2. Investida: aviso de para onde ele vai mais longo: investida_mira 0.9 -> 1.2 s (a linha segue o pato) e
   investida_trava 0.35 -> 0.8 s (a linha travada piscando antes de ele sair); investida_alcance 3000 -> 8000 px
   (na fase 4 ele começa bem fora da tela e a linha de 3000 acabava no meio dela).
3. Investida: enquanto corre, solta duas luzes (projetil_inimigo) perpendiculares à direção em que vai, uma para cada
   lado, a cada deus.investida_tiro_intervalo (0.12 s), com investida_tiro_vel (380), investida_tiro_dano (15) e
   investida_tiro_ttl (4 s).
4. Protetores (canalizador): depois de matar todos, voltavam em canal_respawn 2.5 s; agora 8 s.
5. O feixe do Juízo não mata mais os protetores: antes, esperar o Juízo limpava os protetores e abria Deus, pulando
   essa parte da luta. Sai o evento que zerava a vida do canalizador atingido pelo feixe.
Cada número só muda se ainda estiver no valor de antes.
Rodar uma vez:  python3 tools/t242_deus_ajustes.py
"""
import uuid
from gd_mig import *

MUDA = [('juizo_varrer', 3.5, 2.3), ('investida_mira', 0.9, 1.2), ('investida_trava', 0.35, 0.8), ('investida_alcance', 3000, 8000), ('canal_respawn', 2.5, 8)]
NOVAS = [('investida_tiro_intervalo', 0.12), ('investida_tiro_vel', 380), ('investida_tiro_dano', 15), ('investida_tiro_ttl', 4)]
POS = ('CameraCenterX("", 0) + deus.ox', 'CameraCenterY("", 0) + deus.oy')


def luz(lado):
    ang = f'ToDeg(deus.investida_a) {lado} 90'
    return [X('Create', '', 'projetil_inimigo', POS[0], POS[1], '""'),
            X('ScalableCapability::ScalableBehavior::SetValue', 'projetil_inimigo', 'Scale', '=', 'deus.aneis_escala'),
            X('AnimatableCapability::AnimatableBehavior::SetName', 'projetil_inimigo', 'Animation', '=', '"luz"'),
            X('SetXY', 'projetil_inimigo', '=', f'{POS[0]} - projetil_inimigo.Width() / 2', '=', f'{POS[1]} - projetil_inimigo.Height() / 2'),
            X('AddForceAL', 'projetil_inimigo', ang, 'deus.investida_tiro_vel', '1'),
            X('SetAngle', 'projetil_inimigo', '=', ang),
            X('SetNumberObjectVariable', 'projetil_inimigo', 'dano', '=', 'deus.investida_tiro_dano'),
            X('SetStringObjectVariable', 'projetil_inimigo', 'origem', '=', '"deus"'),
            X('SetStringObjectVariable', 'projetil_inimigo', 'tipo', '=', '"luz"'),
            X('ResetObjectTimer', 'projetil_inimigo', '"vida"'),
            X('SetNumberObjectVariable', 'projetil_inimigo', 'ttl', '=', 'deus.investida_tiro_ttl')]


def migra(d):
    deus = objeto(d, 'deus')
    vs = {x['name']: x for x in deus['variables']}
    for nome, velho, novo in MUDA:
        if vs[nome]['value'] == velho:
            vs[nome]['value'] = novo
    for nome, val in NOVAS:
        if nome not in vs:
            deus['variables'].append({'name': nome, 'persistentUuid': str(uuid.uuid4()), 'type': 'number', 'value': val})

    D = folha(d, 'InimigosParaiso')['events'][4]['events']
    inv = next(e for e in D if e.get('name') == 'Anel azul: investida')['events']
    trava = inv[4]['events'][0]
    assert trava['actions'][0]['parameters'][:3] == ['deus', 'etapa', '='] and trava['actions'][0]['parameters'][3] == '"corre"'
    trava['actions'].append(X('ResetObjectTimer', 'deus', '"investida_tiro"'))
    corre = inv[5]
    assert corre['conditions'][3]['parameters'][:4] == ['deus', 'etapa', '=', '"corre"']
    # um sub-evento por lado: no mesmo evento o segundo Create mantém o primeiro escolhido e as forças se anulam
    corre['events'].append(ev([X('CompareObjectTimer', 'deus', '"investida_tiro"', '>', 'deus.investida_tiro_intervalo')],
                              [X('ResetObjectTimer', 'deus', '"investida_tiro"')], [ev([], luz('+')), ev([], luz('-'))]))

    cria = next(e for e in D if e.get('name') == 'Criação')      # todo timer do deus começa na criação
    zera = next(e for e in todos(cria['events']) if any(x['type']['value'] == 'ResetObjectTimer' and x['parameters'][0] == 'deus'
                                                        for x in e.get('actions') or []))
    zera['actions'].append(X('ResetObjectTimer', 'deus', '"investida_tiro"'))

    juizo = next(e for e in D if e.get('name') == 'Juízo: o feixe')['events']
    feixe = juizo[5]
    antes = len(feixe['events'])
    feixe['events'] = [e for e in feixe['events'] if e.get('object') != 'canalizador']
    assert len(feixe['events']) == antes - 1


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'investida_tiro_vel' for v in objeto(d, 'deus')['variables']), 't242')
