"""Tarefa 228: os níveis dos upgrades abrem conforme as fases terminadas, e a loja toda custa uma partida.

- Nível máximo comprável por progresso (global loja_nivel_fase): inicio 1; depois de terminar o Inferno, 2; depois de
  terminar o Purgatório, 3. No item que chegou no limite, a linha da loja mostra BLOQ, a compra não passa (usa o
  loja_bloq que já existia para o "requer"), o rodapé diz "TERMINE O <FASE> PARA O NIVEL N" e a tela de atributos
  não mostra a prévia do nível travado.
- Fases terminadas ficam na global fases_concluidas (Inferno, Purgatorio, Paraiso), marcadas ao sair pelo portal final
  da fase (Portais) e pela saída do Empíreo (Paraiso), e salvas no pato_save. Save antigo sem fases_concluidas: vem do
  último hub (HubPurgatorio = Inferno terminado; HubParaiso = Inferno e Purgatório).
- Preços: preco_mult 1.5 -> 2.0 nos 7 upgrades (100/200/400 e 200/400/800). A loja toda custa 7000, perto do que uma
  partida inteira solta (~300 do começo + ~4000 Inferno + ~2300 Purgatório + ~750 Paraíso).
Rodar uma vez:  python3 tools/t228_loja_niveis_por_fase.py
"""
import uuid
from gd_mig import *

HUBS = ('Hub', 'HubPurgatorio', 'HubParaiso')
FASES = ('Inferno', 'Purgatorio', 'Paraiso')


def u():
    return str(uuid.uuid4())


def var(nome, tipo, valor):
    return {'name': nome, 'persistentUuid': u(), 'type': tipo, 'value': valor}


def strut(nome, filhos):
    return {'name': nome, 'persistentUuid': u(), 'type': 'structure', 'children': filhos}


def glob(d, nome):
    return next(v for v in d['variables'] if v['name'] == nome)


def todos_ev(d):
    for f in d['externalEvents'] + d['layouts']:
        yield from todos(f['events'])


TRAVA = [
    ev([], [X('SetNumberVariable', 'loja_lim', '=', 'GlobalVariable(loja_nivel_fase.inicio)'),
            X('SetStringVariable', 'loja_prox', '=', '"Inferno"'),
            X('SetStringVariable', 'loja_trava', '=', '""')]),
    ev([X('BooleanVariable', 'fases_concluidas.Inferno', 'True', '')],
       [X('SetNumberVariable', 'loja_lim', '=', 'max(loja_lim, GlobalVariable(loja_nivel_fase.Inferno))'),
        X('SetStringVariable', 'loja_prox', '=', '"Purgatorio"')]),
    ev([X('BooleanVariable', 'fases_concluidas.Purgatorio', 'True', '')],
       [X('SetNumberVariable', 'loja_lim', '=', 'max(loja_lim, GlobalVariable(loja_nivel_fase.Purgatorio))'),
        X('SetStringVariable', 'loja_prox', '=', '""')]),
    ev([X('NumberVariable', 'loja_bloq', '=', '0'), X('NumberVariable', 'loja_nivel', '<', 'loja_max'),
        X('NumberVariable', 'loja_nivel', '>=', 'loja_lim'), X('BuiltinCommonInstructions::CompareStrings', 'loja_prox', '!=', '""')],
       [X('SetNumberVariable', 'loja_bloq', '=', '1'), X('SetStringVariable', 'loja_trava', '=', 'loja_prox')]),
]

RODAPE = ev([X('BooleanVariable', 'loja_aberta', 'True', ''), X('BuiltinCommonInstructions::CompareStrings', 'loja_sel_trava', '!=', '""')],
            [X('SetStringVariable', 'ui_lin.rodape.l0.desc', '=',
               '"TERMINE O " + GlobalVariableString(placar_niveis[loja_sel_trava].nome) + " PARA O NIVEL " + ToString(loja_sel_nivel + 1)'),
             X('SetStringVariable', 'ui_lin.rodape.l0.desc_cor', '=', 'GlobalVariableString(ui_cor_vermelho)'),
             X('SetStringVariable', 'ui_lin.rodape.l0.acao_cor', '=', 'GlobalVariableString(ui_cor_dim)')])

LOAD_VELHO = '      for (const k of ["moedas_total", "mortes", "upgrades", "armas", "waypoints", "corrida", "corridas", "jogador_nome", "ultimo_hub"]) if (k in s && k !== "ultimo_hub") poe(V.get(k), s[k]);'
SAVE_VELHO = '        for (const k of ["moedas_total", "mortes", "upgrades", "armas", "waypoints", "corrida", "corridas", "jogador_nome", "ultimo_hub"]) if (V.has(k)) o[k] = V.get(k).toJSObject();'
LISTA_VELHA = '"jogador_nome", "ultimo_hub"]'
LISTA_NOVA = '"jogador_nome", "ultimo_hub", "fases_concluidas"]'
DERIVA = [
    '      // save de antes das fases_concluidas (t228): as fases terminadas vêm do último hub visitado',
    '      if (!("fases_concluidas" in s)) {',
    '        const F = V.get("fases_concluidas"), h = V.get("ultimo_hub").getAsString();',
    '        if (h === "HubPurgatorio" || h === "HubParaiso") F.getChild("Inferno").setBoolean(true);',
    '        if (h === "HubParaiso") F.getChild("Purgatorio").setBoolean(true);',
    '      }',
]


def migra(d):
    # globais
    d['variables'].append(strut('fases_concluidas', [var(f, 'boolean', False) for f in FASES]))
    d['variables'].append(strut('loja_nivel_fase', [var('inicio', 'number', 1), var('Inferno', 'number', 2), var('Purgatorio', 'number', 3)]))
    # variáveis de cena dos hubs (as outras loja_* moram lá)
    for h in HUBS:
        L = next(l for l in d['layouts'] if l['name'] == h)
        tem = {v['name'] for v in L['variables']}
        assert 'loja_bloq' in tem, h
        for nome, tipo, val in (('loja_lim', 'number', 0), ('loja_prox', 'string', ''), ('loja_trava', 'string', ''), ('loja_sel_trava', 'string', '')):
            if nome not in tem:
                L['variables'].append(var(nome, tipo, val))
    # preços
    for item in glob(d, 'loja_catalogo')['children']:
        f = {x['name']: x for x in item['children']}
        if f['preco_mult']['value'] == 1.5:
            f['preco_mult']['value'] = 2.0

    # trava por fase na loja: depois do "requer" (Loja > Menu > ForEach das linhas, sub-evento 3)
    linhas = folha(d, 'Loja')['events'][2]['events'][4]
    req = linhas['events'][3]
    assert 'loja_req' in json.dumps(req['conditions']) and req['actions'][0]['parameters'][:3] == ['loja_bloq', '=', '1']
    linhas['events'][4:4] = TRAVA
    sel = next(e for e in linhas['events'] if any(a['parameters'][:3] == ['loja_sel_bloq', '=', 'loja_bloq'] for a in e.get('actions') or []))
    sel['actions'].append(X('SetStringVariable', 'loja_sel_trava', '=', 'loja_trava'))

    # rodapé da tela da loja (Hubs): explica a trava
    H = folha(d, 'Hubs')['events'][2]['events']
    i = next(i for i, e in enumerate(H) if any(a['parameters'][:1] == ['ui_lin.rodape.l0.desc'] for a in e.get('actions') or []))
    H.insert(i + 1, RODAPE)

    # prévia do próximo nível na tela de atributos: só quando o nível pode ser comprado
    prev = [e for e in H if any(a['parameters'][:3] == ['stats_nivel[loja_sel_id]', '+', '1'] for a in e.get('actions') or [])]
    assert len(prev) == 1
    prev[0]['conditions'].append(X('NumberVariable', 'loja_sel_bloq', '=', '0'))

    # fase terminada
    P = folha(d, 'Portais')['events'][4]['events'][1]['events'][1]
    assert P['conditions'][0]['parameters'][:3] == ['portal', 'final', 'True']
    P['actions'].append(X('SetBooleanVariable', 'fases_concluidas[CurrentSceneName()]', 'True', ''))
    par = next(l for l in d['layouts'] if l['name'] == 'Paraiso')['events'][10]['events'][1]
    assert par['actions'][0]['type']['value'] == 'Scene' and par['actions'][0]['parameters'][1] == 'proxima_cena'
    par['actions'].insert(0, X('SetBooleanVariable', 'fases_concluidas[CurrentSceneName()]', 'True', ''))

    # save
    ach = 0
    for e in todos_ev(d):
        c = e.get('inlineCode')
        if e.get('type') != 'BuiltinCommonInstructions::JsCode':
            continue
        if LOAD_VELHO in c:
            i = c.index(LOAD_VELHO)
            c[i] = c[i].replace(LISTA_VELHA, LISTA_NOVA)
            assert 'ultimo_hub' in c[i + 1]
            c[i + 2:i + 2] = DERIVA
            ach += 1
        if SAVE_VELHO in c:
            i = c.index(SAVE_VELHO)
            c[i] = c[i].replace(LISTA_VELHA, LISTA_NOVA)
            ach += 1
    assert ach == 2, ach


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'loja_nivel_fase' for v in d['variables']), 't228')
