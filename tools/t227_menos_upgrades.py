"""Tarefa 227: menos upgrades na loja (o jogo é curto).

A loja tinha 12 upgrades; ficam 7: Cadência, Dano, Velocidade, Vida, Ricochete, Perfuração e Eletricidade.
- Recarga sai e entra na Cadência: cada nível de Cadência também multiplica a recarga por pato.upg_recarga
  (Aplicar upgrades e a prévia de RECARGA na tela de atributos passam a ler upgrades.cadencia / stats_nivel.cadencia).
- Pulo, Vampirismo e Estilhaços saem da loja (a lógica deles fica, mas o nível fica sempre 0).
- Laser sai da loja e fica sempre ligado: a mira a laser passa a depender da global mira_laser (verdadeiro).
- Tela de atributos do pato: saem as linhas PULOS NO AR e LASER (7 -> 5 linhas).
- Save antigo: quem já tinha comprado um upgrade que saiu recebe de volta as moedas gastas e o nível vai a 0.
  Os preços para a devolução ficam na global upgrades_removidos (copiados do catálogo antes de tirar).
Rodar uma vez:  python3 tools/t227_menos_upgrades.py
"""
import copy
import uuid
from gd_mig import *

SAEM = ('recarga', 'pulo', 'vampirismo', 'estilhaco', 'laser')
DESC_CADENCIA = '-15% de espera entre tiros e -20% de recarga'

REFUND = [
    '      // upgrades que saíram da loja (t227): devolve as moedas gastas neles e zera o nível',
    '      const RM = V.get("upgrades_removidos"), UP = V.get("upgrades");',
    '      for (const id of Object.keys(RM.getAllChildren())) {',
    '        const n = UP.hasChild(id) ? UP.getChild(id).getAsNumber() : 0;',
    '        if (n <= 0) continue;',
    '        const base = RM.getChild(id).getChild("preco_base").getAsNumber(), mult = RM.getChild(id).getChild("preco_mult").getAsNumber();',
    '        let total = 0;',
    '        for (let i = 0; i < n; i++) total += Math.round(base * Math.pow(mult, i));',
    '        V.get("moedas_total").add(total);',
    '        UP.getChild(id).setNumber(0);',
    '      }',
]


def u():
    return str(uuid.uuid4())


def numvar(nome, valor):
    return {'name': nome, 'persistentUuid': u(), 'type': 'number', 'value': valor}


def glob(d, nome):
    return next(v for v in d['variables'] if v['name'] == nome)


def todos_ev(d):
    for f in d['externalEvents'] + d['layouts']:
        yield from todos(f['events'])


def troca_texto(d, velho, novo):
    n = 0
    for e in todos_ev(d):
        for inst in (e.get('conditions') or []) + (e.get('actions') or []):
            for k, p in enumerate(inst.get('parameters', [])):
                if velho in p:
                    inst['parameters'][k] = p.replace(velho, novo)
                    n += 1
    return n


def migra(d):
    # 1. catálogo: guarda os preços dos que saem e tira
    cat = glob(d, 'loja_catalogo')
    rem = {'name': 'upgrades_removidos', 'persistentUuid': u(), 'type': 'structure', 'children': []}
    fica = []
    for item in cat['children']:
        f = {x['name']: x for x in item['children']}
        if f['id']['value'] in SAEM:
            rem['children'].append({'name': f['id']['value'], 'persistentUuid': u(), 'type': 'structure', 'children': [
                numvar('preco_base', f['preco_base']['value']), numvar('preco_mult', f['preco_mult']['value'])]})
        else:
            fica.append(item)
            if f['id']['value'] == 'cadencia':
                f['descricao']['value'] = DESC_CADENCIA
    assert len(rem['children']) == len(SAEM), [c['name'] for c in rem['children']]
    cat['children'] = fica
    d['variables'].append(rem)
    d['variables'].append({'name': 'mira_laser', 'persistentUuid': u(), 'type': 'boolean', 'value': True})

    # 2. recarga vem da cadência
    assert troca_texto(d, 'GlobalVariable(upgrades.recarga)', 'GlobalVariable(upgrades.cadencia)') == 3
    assert troca_texto(d, 'GlobalVariable(stats_nivel.recarga)', 'GlobalVariable(stats_nivel.cadencia)') >= 1

    # 3. laser sempre ligado (global mira_laser)
    n = 0
    for e in todos(folha(d, 'Jogador')['events']):
        for c in e.get('conditions') or []:
            if c['type']['value'] == 'BuiltinCommonInstructions::CompareNumbers' and c['parameters'][:3] == ['GlobalVariable(upgrades.laser)', '>', '0']:
                c['type']['value'] = 'BooleanVariable'
                c['parameters'] = ['mira_laser', 'True', '']
                n += 1
    assert n == 2, n

    # 4. tela de atributos do pato: tira PULOS NO AR (l2) e LASER (l6), renumera l3..l5 -> l2..l4
    H = folha(d, 'Hubs')['events'][2]['events']
    tx = lambda e: json.dumps(e, ensure_ascii=False)
    antes = len(H)

    def cria_lpato(e):
        a = e.get('actions') or []
        if not any(x['type']['value'] == 'SetStringObjectVariable' and x['parameters'][:2] == ['ui_txt', 'card'] and x['parameters'][3] == '"lpato"' for x in a):
            return None
        return next((x for x in a if x['type']['value'] == 'SetNumberObjectVariable' and x['parameters'][:2] == ['ui_txt', 'linha']), None)

    def conteudo(e, k):
        return f'"ui_lin.lpato.l{k}.' in tx(e)

    novo = []
    for e in H:
        lin = cria_lpato(e)
        if lin is not None and lin['parameters'][3] in ('2', '6'):
            continue
        if lin is None and (conteudo(e, 2) or conteudo(e, 6)):
            continue
        if lin is not None and lin['parameters'][3] in ('3', '4', '5'):
            lin['parameters'][3] = str(int(lin['parameters'][3]) - 1)
        novo.append(e)
    assert antes - len(novo) == 8, antes - len(novo)
    H[:] = novo
    for k in (3, 4, 5):
        s = json.loads(json.dumps(H).replace(f'ui_lin.lpato.l{k}.', f'ui_lin.lpato.l{k - 1}.'))
        H[:] = s
    n = 0
    for e in H:
        for a in e.get('actions') or []:
            if a['parameters'][:3] == ['ui_card.lpato.linhas', '=', '7']:
                a['parameters'][2] = '5'
                n += 1
    assert n == 1, n
    lp = next(c for c in glob(d, 'ui_lin')['children'] if c['name'] == 'lpato')
    lp['children'] = [c for c in lp['children'] if c['name'] not in ('l5', 'l6')]

    # 5. save antigo: devolve as moedas dos upgrades que saíram
    achou = 0
    for e in todos_ev(d):
        c = e.get('inlineCode')
        if e.get('type') == 'BuiltinCommonInstructions::JsCode' and any('getItem("pato_save")' in l for l in c):
            i = next(i for i, l in enumerate(c) if 'for (const k of ["moedas_total"' in l)
            c[i + 2:i + 2] = REFUND
            assert 'ultimo_hub' in c[i + 1]
            achou += 1
    assert achou == 1, achou


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'upgrades_removidos' for v in d['variables']), 't227')
