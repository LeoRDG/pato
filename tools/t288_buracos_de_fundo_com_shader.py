"""Tarefa 288: os buracos de fundo (t287) ficavam feios (disco chapado com um anel) e caíam bem na coluna de vento da subida.
- O desenho chapado (objeto buraco_fundo e seus eventos) sai. O shader da lente gravitacional dos buracos do Juízo (t262/t263:
  lente, sombra, anel de fótons e disco de acreção no negro; lente divergente e jatos de luz no branco) passa a valer também
  fora do Juízo, para os buracos de fundo: posição buraco_negro_x/y e buraco_branco_x/y, raio buraco_horizonte e
  buraco_branco_raio, intensidade buraco_vis (0 de dia, 1 no céu escuro). Durante o Juízo continua valendo o dos buracos grandes.
- buraco_vis continua sendo calculado todo quadro (evento no lugar do desenho).
- Os buracos mudam de lado, longe da coluna de vento: negro à direita (buraco_negro_x -640 -> 560), branco à esquerda
  (buraco_branco_x 620 -> -700); só se os valores ainda forem os da t287 (se você já mexeu, ficam como estão).
Rodar uma vez:  python3 tools/t288_buracos_de_fundo_com_shader.py
"""
from gd_mig import *

B = 'buraco_fundo'


def tem(e, tipo, *inicio):
    return any(a['type']['value'] == tipo and a['parameters'][:len(inicio)] == list(inicio) for a in e.get('actions', []))


def migra(d):
    deus = objeto(d, 'deus')
    for v in deus['variables']:
        if v['name'] == 'buraco_negro_x' and v['value'] == -640:
            v['value'] = 560
        if v['name'] == 'buraco_branco_x' and v['value'] == 620:
            v['value'] = -700
    est = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')['events']
    cria = [e for e in est if tem(e, 'Create', '', B)]
    desenha = [e for e in est if tem(e, 'PrimitiveDrawing::Circle', B)]
    assert len(cria) == 1 and len(desenha) == 1
    est.remove(cria[0])
    i = est.index(desenha[0])
    est[i] = ev([X('SceneInstancesCount', '', 'deus', '>', '0'), bol('deus', 'juizo_ativo', False)],
                [desenha[0]['actions'][0]])  # só a conta do buraco_vis
    assert est[i]['actions'][0]['parameters'][:2] == ['deus', 'buraco_vis']
    d['objects'] = [o for o in d['objects'] if o['name'] != B]

    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    (js,) = [e for e in j['events'] if e.get('type') == 'BuiltinCommonInstructions::JsCode']
    c = '\n'.join(js['inlineCode']) if isinstance(js['inlineCode'], list) else js['inlineCode']
    era_lista = isinstance(js['inlineCode'], list)

    def troca(a, b):
        nonlocal c
        assert c.count(a) == 1, a
        c = c.replace(a, b)

    troca('const ativo = !!v && v.get("juizo_ativo").getAsBoolean() && !v.get("morto").getAsBoolean();\nfor (const f of cache.filtros) f.enabled = ativo;\nif (!ativo) return;',
          'const vivo = !!v && !v.get("morto").getAsBoolean();\nconst juizo = vivo && v.get("juizo_ativo").getAsBoolean();\n'
          '// t288: fora do Juízo o mesmo shader desenha os buracos de fundo (buraco_*), só com o céu escuro (buraco_vis)\n'
          'const fundo = vivo && !juizo && v.get("buraco_vis").getAsNumber() > 0;\n'
          'for (const f of cache.filtros) f.enabled = juizo || fundo;\nif (!juizo && !fundo) return;')
    troca('const tamNegro = n("juizo_buraco_tam_ini") + (1 - n("juizo_buraco_tam_ini")) * n("juizo_negro_e");\nconst brancoAtivo = v.get("juizo_branco_ativo").getAsBoolean();',
          'const tamNegro = n("juizo_buraco_tam_ini") + (1 - n("juizo_buraco_tam_ini")) * n("juizo_negro_e");\nconst brancoAtivo = fundo || v.get("juizo_branco_ativo").getAsBoolean();')
    troca('  u.negro = [tela.width / 2 + n("juizo_negro_ox") * z, tela.height / 2 + n("juizo_negro_oy") * z];\n  u.negroR = n("juizo_buraco_raio") * tamNegro * z;\n  u.negroK = n("juizo_negro_e");\n'
          '  u.branco = [tela.width / 2 + n("juizo_branco_ox") * z, tela.height / 2 + n("juizo_branco_oy") * z];\n  u.brancoR = n("juizo_buraco_raio") * n("juizo_branco_s") * z;\n  u.brancoK = brancoAtivo ? n("juizo_branco_e") : 0;',
          '  if (juizo) {\n    u.negro = [tela.width / 2 + n("juizo_negro_ox") * z, tela.height / 2 + n("juizo_negro_oy") * z];\n    u.negroR = n("juizo_buraco_raio") * tamNegro * z;\n    u.negroK = n("juizo_negro_e");\n'
          '    u.branco = [tela.width / 2 + n("juizo_branco_ox") * z, tela.height / 2 + n("juizo_branco_oy") * z];\n    u.brancoR = n("juizo_buraco_raio") * n("juizo_branco_s") * z;\n    u.brancoK = brancoAtivo ? n("juizo_branco_e") : 0;\n'
          '  } else {\n    u.negro = [tela.width / 2 + n("buraco_negro_x") * z, tela.height / 2 + n("buraco_negro_y") * z];\n    u.negroR = n("buraco_horizonte") * z;\n    u.negroK = n("buraco_vis");\n'
          '    u.branco = [tela.width / 2 + n("buraco_branco_x") * z, tela.height / 2 + n("buraco_branco_y") * z];\n    u.brancoR = n("buraco_branco_raio") * z;\n    u.brancoK = n("buraco_vis");\n  }')
    js['inlineCode'] = c.split('\n') if era_lista else c


if __name__ == '__main__':
    roda(migra, lambda d: not any(o['name'] == B for o in d['objects']), 't288')
