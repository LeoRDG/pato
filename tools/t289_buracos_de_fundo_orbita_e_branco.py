"""Tarefa 289: corrige os buracos de fundo (t287/t288).
- As estrelas caíam em linha reta (sem momento angular) e atravessavam o buraco subindo e descendo na mesma coluna; a velocidade
  inicial vinha dos saltos da rolagem (batia no limite). Agora a captura limita a velocidade da rolagem (buraco_vcap) e soma uma
  velocidade tangencial de buraco_orbita_k vezes a velocidade circular sqrt(buraco_g / r), com sentido sorteado; um pequeno
  arrasto (buraco_arrasto, 1/s) faz as estrelas espiralarem para dentro. buraco_vmax cai de 2400 para 1500 (só se ainda for 2400).
- O buraco branco era só uma lente e aparecia escuro: o shader ganha um disco branco (uniform brancoDisco, variável
  buraco_branco_disco; 0 no Juízo, que desenha o dele).
Rodar uma vez:  python3 tools/t289_buracos_de_fundo_orbita_e_branco.py
"""
from gd_mig import *

NX, NY = 'deus.buraco_negro_x', 'deus.buraco_negro_y'
DT = 'TimeDelta()'


def migra(d):
    ids = Ids('t289')
    deus = objeto(d, 'deus')
    poe_vars(ids, deus['variables'], 'deus', [('buraco_orbita_k', 0.6), ('buraco_arrasto', 0.12), ('buraco_vcap', 300), ('buraco_branco_disco', 1)])
    for v in deus['variables']:
        if v['name'] == 'buraco_vmax' and v['value'] == 2400:
            v['value'] = 1500
    est = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')['events']
    (cap,) = [e for e in est if any(a['parameters'][:3] == ['estrela', 'gr', '='] for a in e.get('actions', []))
              and any(s['actions'] and s['actions'][0]['parameters'][:3] == ['estrela', 'est', '=']
                      and s['actions'][0]['parameters'][3] == '"grav"' for s in e.get('events', []))]
    (sub,) = cap['events']
    acts = sub['actions']
    acts[:] = [a for a in acts if a['parameters'][:2] not in (['estrela', 'gvx'], ['estrela', 'gvy'])]
    rx, ry = f'(estrela.x_ - {NX})', f'(estrela.y_ - {NY})'
    vc = 'sqrt(deus.buraco_g / max(estrela.gr, deus.buraco_soft))'
    sg = '(2 * Random(1) - 1)'
    sc = f'clamp((estrela.y_ - estrela.py_) / max({DT}, deus.buraco_dt_min), -deus.buraco_vcap, deus.buraco_vcap)'
    acts += [setn('estrela', 'gvx', '=', f'-{ry} / max(estrela.gr, 1) * {sg} * deus.buraco_orbita_k * {vc}'),
             setn('estrela', 'gvy', '=', f'{sc} + {rx} / max(estrela.gr, 1) * {sg} * deus.buraco_orbita_k * {vc}')]
    # os dois sorteios precisam ser o mesmo: guarda o sinal numa variável da estrela
    acts[-2]['parameters'][3] = acts[-2]['parameters'][3].replace(sg, 'estrela.gang')
    acts[-1]['parameters'][3] = acts[-1]['parameters'][3].replace(sg, 'estrela.gang')
    acts.insert(len(acts) - 2, setn('estrela', 'gang', '=', sg))
    # arrasto na gravidade
    (grav,) = [e for e in est if any(a['parameters'][:3] == ['estrela', 'gdx', '='] for a in e.get('actions', []))
               and any(c['parameters'][:3] == ['estrela', 'est', '='] for c in e.get('conditions', []))
               and not any(a['parameters'][:3] == ['estrela', 'espera', '-'] for a in e['actions'])]
    ga = grav['actions']
    i = next(k for k, a in enumerate(ga) if a['parameters'][:3] == ['estrela', 'x_', '+'])
    ga[i:i] = [setn('estrela', 'gvx', '-', f'estrela.gvx * min(1, deus.buraco_arrasto * {DT})'),
               setn('estrela', 'gvy', '-', f'estrela.gvy * min(1, deus.buraco_arrasto * {DT})')]
    # disco branco no shader
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    (js,) = [e for e in j['events'] if e.get('type') == 'BuiltinCommonInstructions::JsCode']
    lista = isinstance(js['inlineCode'], list)
    c = '\n'.join(js['inlineCode']) if lista else js['inlineCode']

    def troca(a, b):
        nonlocal c
        assert c.count(a) == 1, a
        c = c.replace(a, b)

    troca('uniform float brancoK;\\n', 'uniform float brancoK;\\nuniform float brancoDisco;\\n')
    troca('  c = mix(c, vec4(0.0, 0.0, 0.0, fundo), clamp(dentro, 0.0, 1.0));\\n',
          '  c = mix(c, vec4(0.0, 0.0, 0.0, fundo), clamp(dentro, 0.0, 1.0));\\n'
          '  float rbd = sqrt(rb2);\\n  float disco = (1.0 - smoothstep(brancoR * 0.8, brancoR * 1.05, rbd)) * brancoK * brancoDisco;\\n'
          '  c = mix(c, vec4(1.0, 1.0, 1.0, 1.0), clamp(disco, 0.0, 1.0));\\n')
    troca('negro: [0, 0], negroR: 0,', 'brancoDisco: 0, negro: [0, 0], negroR: 0,')
    troca('    u.brancoK = n("buraco_vis");\n', '    u.brancoK = n("buraco_vis");\n    u.brancoDisco = n("buraco_branco_disco");\n')
    troca('    u.brancoK = brancoAtivo ? n("juizo_branco_e") : 0;\n', '    u.brancoK = brancoAtivo ? n("juizo_branco_e") : 0;\n    u.brancoDisco = 0;\n')
    js['inlineCode'] = c.split('\n') if lista else c


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'buraco_orbita_k' for v in objeto(d, 'deus')['variables']), 't289')
