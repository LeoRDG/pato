"""Tarefa 266: cada inimigo da fase pontua uma vez só por corrida, e o que já morreu não volta.
Ir ao hub pelo portal só pausa a corrida; ao voltar a cena recomeça e todos os inimigos nascem de novo, então matar
os mesmos inimigos perto do ponto de volta e ir e voltar pelo portal dava mais pontos de abate do que a multa de
placar.pts_ida_hub. Agora:
- no começo da cena cada inimigo posto na fase ganha abate_id (nome do objeto + id da instância, ou a posição);
- ao morrer, se o abate_id dele já está em corrida.abatidos ele conta como invocada (não entra em abates nem em
  pts_abates; moedas e vampirismo continuam); se não, o id entra na lista;
- corrida.abatidos é zerada quando começa uma corrida nova e vai junto com a corrida pausada (corridas[fase]) e com o
  save, então recarregar a página também não libera os abates de novo.
- no começo da cena, se a fase está continuando uma corrida (voltou do hub ou morreu), os inimigos cujo abate_id já
  está em abatidos são apagados antes de aparecer, como o guardião do Paraíso; os da lista abate_voltam (chefes, que
  têm aura, anéis, fumaça e eventos de "chefe sumiu") voltam como antes, e pontuar de novo continua barrado acima.
Inimigos criados durante a fase (invocações, protetores que voltam) não têm abate_id e pontuam como antes.
Rodar uma vez:  python3 tools/t266_abate_conta_uma_vez.py
"""
from gd_mig import *

ids = Ids('t266')
MARCA = '// Abate uma vez (t266)'


def js(linhas, objetos=''):
    linhas = ['try {'] + ['  ' + l for l in linhas] + ['} catch (e) { /* placar falhou: o jogo continua */ }']
    return {'type': 'BuiltinCommonInstructions::JsCode', 'inlineCode': linhas, 'parameterObjects': objetos,
            'useStrict': True, 'eventsSheetExpanded': False}


VOLTAM = 'demonio_chefe;cutulu;roda_anjo;deus'

ID_NO_COMECO = js([
    MARCA + ': no começo da cena cada inimigo posto na fase ganha um id fixo (o mesmo toda vez que a cena recomeça).',
    '// Se a fase continua uma corrida (voltou do hub ou morreu), o que já foi abatido nela não nasce de novo,',
    '// menos os nomes de abate_voltam (separados por ;). A corrida da fase pode estar em corrida ou ainda pausada em',
    '// corridas[fase], conforme a folha Jogador já rodou ou não neste quadro.',
    'const V = runtimeScene.getGame().getVariables();',
    'const cena = runtimeScene.getName();',
    'const C = V.get("corrida"), T = V.get("corridas");',
    'const ativa = (r) => r.getChild("ativa").getAsBoolean();',
    'const run = ativa(C) && C.getChild("nivel").getAsString() === cena ? C',
    '  : T.hasChild(cena) && ativa(T.getChild(cena)) ? T.getChild(cena) : null;',
    'const A = run && run.hasChild("abatidos") ? run.getChild("abatidos") : null;',
    'const voltam = V.get("abate_voltam").getAsString().split(";").map((n) => n.trim()).filter(Boolean);',
    'const some = [];',
    'for (const o of objects) {',
    '  const id = o.getName() + "@" + (o.persistentUuid || Math.round(o.getX()) + "," + Math.round(o.getY()));',
    '  o.getVariables().get("abate_id").setString(id);',
    '  if (A && A.hasChild(id) && !voltam.includes(o.getName())) some.push(o);',
    '}',
    'for (const o of some) o.deleteFromScene(runtimeScene);',
], 'Inimigo')

CONTA_UMA_VEZ = js([
    MARCA + ': o inimigo que já pontuou nesta corrida (morto antes de ir ao hub ou de morrer) conta como invocada.',
    'const A = runtimeScene.getGame().getVariables().get("corrida").getChild("abatidos");',
    'for (const o of objects) {',
    '  const V = o.getVariables();',
    '  const id = V.has("abate_id") ? V.get("abate_id").getAsString() : "";',
    '  if (!id) continue;',
    '  if (A.hasChild(id)) V.get("invocada").setBoolean(true);',
    '  else A.getChild(id).setBoolean(true);',
    '}',
], 'Inimigo')

ZERA = js([
    MARCA + ': corrida nova, nenhum inimigo abatido ainda.',
    'runtimeScene.getGame().getVariables().get("corrida").getChild("abatidos").clearChildren();',
])


def pontua(d):
    g = acha(folha(d, 'Combate')['events'], 'Morte do Inimigo')
    (morre,) = [e for e in g['events'] if any(c['type']['value'] == 'BooleanObjectVariable' and c['parameters'][1] == 'morto'
                                              and c['parameters'][2] == 'False' for c in e.get('conditions', []))]
    (conta,) = [e for e in morre['events'] if any(a['type']['value'] == 'SetNumberVariable' and a['parameters'][0] == 'corrida.abates'
                                                  for a in e.get('actions', []))]
    return g, morre, conta


def nova(d):
    (e,) = [e for e in todos(folha(d, 'Jogador')['events'])
            if any(c['type']['value'] == 'BooleanVariable' and c['parameters'][:2] == ['corrida.nova', 'True'] for c in e.get('conditions', []))
            and any(a['type']['value'] == 'SetNumberVariable' and a['parameters'][0] == 'corrida.idas_hub' for a in e.get('actions', []))]
    return e


def migra(d):
    poe_vars(ids, d['variables'], 'global', [('abate_voltam', VOLTAM)])
    corrida = next(v for v in d['variables'] if v['name'] == 'corrida')
    if not any(c['name'] == 'abatidos' for c in corrida['children']):
        corrida['children'].append({'name': 'abatidos', 'persistentUuid': ids('var/corrida/abatidos'),
                                    'type': 'structure', 'children': []})
    g, morre, conta = pontua(d)
    g['events'].insert(0, ev([X('DepartScene', '')], [], [ID_NO_COMECO]))
    morre['events'].insert(morre['events'].index(conta), CONTA_UMA_VEZ)
    e = nova(d)
    e.setdefault('events', []).insert(0, ZERA)


if __name__ == '__main__':
    roda(migra, lambda d: MARCA in json.dumps(folha(d, 'Combate'), ensure_ascii=False), 't266')
