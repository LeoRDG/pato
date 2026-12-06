"""Tarefa 280: as estrelas do céu do chefe final ficam mais variadas: cores diferentes, tamanhos diferentes, piscar diferente.
- Cor: sorteada da variável global estrela_paleta (lista de cores "r;g;b" editável no editor; repetir uma cor a deixa mais comum).
  Substitui o sorteio antigo de azul-claro (estrela_cor_min/max, que deixam de ser usadas).
- Tamanho: cada estrela ganha estrela.tam, de estrela_tam_min a estrela_tam_max (curva estrela_tam_curva: maior que 1 = muitas
  pequenas e poucas grandes), que multiplica o tamanho que já vinha da profundidade.
- Piscar: cada estrela pisca numa velocidade própria (estrela.pisca_k, de estrela_pisca_k_min a estrela_pisca_k_max vezes a base).
- Conserto: no fim do Juízo as estrelas voltam por onde o feixe passou nos dois sentidos da varrida (t279).
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t280_estrelas_dinamicas.py
"""
from gd_mig import *

ids = Ids('t280')
VARS_DEUS = [('estrela_tam_min', 0.5), ('estrela_tam_max', 2.2), ('estrela_tam_curva', 2.5),
             ('estrela_pisca_k_min', 0.5), ('estrela_pisca_k_max', 2)]
PALETA = ['255;255;255', '255;255;255', '255;255;255', '190;215;255', '140;180;255', '150;240;255',
          '255;240;170', '255;190;130', '255;150;170', '200;160;255']
VARS_ESTRELA = [('tam', 1), ('pisca_k', 1), ('tipo', 0)]


def tem(e, tipo, *inicio):
    return any(a['type']['value'] == tipo and a['parameters'][:len(inicio)] == list(inicio) for a in e.get('actions', []))


def migra(d):
    deus = objeto(d, 'deus')
    poe_vars(ids, deus['variables'], 'deus', VARS_DEUS)
    if not any(v['name'] == 'estrela_paleta' for v in d['variables']):
        d['variables'].append({'name': 'estrela_paleta', 'persistentUuid': ids('var/deus/estrela_paleta'), 'type': 'array',
                                  'children': [{'type': 'string', 'value': c} for c in PALETA]})
    poe_vars(ids, objeto(d, 'estrela')['variables'], 'estrela', VARS_ESTRELA)

    g = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')
    evs = list(todos(g['events']))

    (cria,) = [e for e in evs if tem(e, 'Create', '', 'estrela')]
    a = cria['actions']
    (i,) = [k for k, x in enumerate(a) if x['type']['value'] == 'ChangeColor']
    a[i:i + 1] = [
        setn('estrela', 'tipo', '=', 'RandomInRange(0, GlobalVariableChildCount(estrela_paleta) - 1)'),
        X('ChangeColor', 'estrela', 'estrela_paleta[estrela.tipo]'),
        setn('estrela', 'tam', '=', 'deus.estrela_tam_min + (deus.estrela_tam_max - deus.estrela_tam_min) * pow(RandomFloat(1), deus.estrela_tam_curva)'),
        setn('estrela', 'pisca_k', '=', 'RandomFloatInRange(deus.estrela_pisca_k_min, deus.estrela_pisca_k_max)'),
    ]
    (esc,) = [x for x in a if x['type']['value'].endswith('SetValue') and x['parameters'][:2] == ['estrela', 'Scale']]
    esc['parameters'][3] = f'({esc["parameters"][3]}) * estrela.tam'

    (pisca,) = [e for e in evs if tem(e, 'OpacityCapability::OpacityBehavior::SetValue', 'estrela')]
    (op,) = [x for x in pisca['actions'] if x['type']['value'].startswith('OpacityCapability')]
    assert 'TimeFromStart() * deus.estrela_pisca_vel +' in op['parameters'][3]
    op['parameters'][3] = op['parameters'][3].replace('TimeFromStart() * deus.estrela_pisca_vel +', 'TimeFromStart() * deus.estrela_pisca_vel * estrela.pisca_k +')

    # voltam por onde o feixe passou, nos dois sentidos
    (volta,) = [e for e in evs if e.get('conditions') and 'juizo_ang' in json.dumps(e['conditions'])
                and tem(e, 'SetStringObjectVariable', 'estrela', 'est', '=', '"volta"')]
    (c,) = [c for c in volta['conditions'] if c['type']['value'].endswith('CompareNumbers')]
    assert c['parameters'][1:] == ['>', 'deus.juizo_ang']
    c['parameters'] = ['deus.juizo_sentido * (deus.juizo_ang - ' + c['parameters'][0] + ')', '>', '0']


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'estrela_paleta' for v in d['variables']), 't280')
