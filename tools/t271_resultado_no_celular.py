"""Tarefa 271: tela de fim de fase no celular: sai com um toque e fica centrada.
- Toque: o jogo desliga touchSimulateMouse (os controles de toque), então tocar não contava como o clique esquerdo
  que fecha a tela. O Ou de Voltar para o hub ganha HasAnyTouchOrMouseStarted, e a dica vira
  "TOQUE PARA CONTINUAR" quando os controles de toque estão ligados (toque.ativo); traducao_en ganha
  TOQUE PARA CONTINUAR -> TAP TO CONTINUE.
- Centro: no celular o jogo desenha num buffer menor (desempenho.resolucao_celular, 0.7) e o GDevelop põe a escala de
  cada cena em largura do buffer / largura do jogo, o que encolhe a cena para o canto de cima à esquerda. O bloco
  Desempenho (celular) da folha Combate corrigia isso a cada quadro, mas só nas cenas que têm essa folha: Resultado,
  Menu e Vitoria ficavam encolhidas. Agora o mesmo script troca, uma vez para o jogo todo, o cálculo da escala da cena
  (RuntimeScenePixiRenderer.onGameResolutionResized) pela largura lógica da tela (screen.width, sem a resolução do
  buffer): com resolução 1 dá o mesmo de antes, com 0.7 dá 1. Vale para qualquer cena criada depois.
Rodar uma vez:  python3 tools/t271_resultado_no_celular.py
"""
from gd_mig import *

ids = Ids('t271')
MARCA = '// Escala das cenas no celular (t271)'
DICA_VELHA = '    txt("dica", "ESPACO, ENTER OU CLIQUE PARA CONTINUAR", W / 2, H - n("y_dica_base"), n("tam_dica"), cor("ui_cor_dim"), "meio");'
DICA_NOVA = ['    // no celular (controles de toque ligados) a dica é o toque (t271)',
             '    const dica = V.get("toque").getChild("ativo").getAsBoolean() ? "TOQUE PARA CONTINUAR" : "ESPACO, ENTER OU CLIQUE PARA CONTINUAR";',
             '    txt("dica", dica, W / 2, H - n("y_dica_base"), n("tam_dica"), cor("ui_cor_dim"), "meio");']
ESCALA = [
    '  ' + MARCA + ': a escala de toda cena vem da largura lógica da tela, não da do buffer, então a',
    '  // resolução menor do celular não encolhe as cenas que não têm este bloco (Resultado, Menu, Vitoria). Uma vez só.',
    '  if (!gdjs.__escalaLogica && gdjs.RuntimeScenePixiRenderer) {',
    '    gdjs.__escalaLogica = true;',
    '    const P = gdjs.RuntimeScenePixiRenderer.prototype;',
    '    const original = P.onGameResolutionResized;',
    '    P.onGameResolutionResized = function (...a) {',
    '      const r = original.apply(this, a);',
    '      const pr = this._runtimeGameRenderer && this._runtimeGameRenderer.getPIXIRenderer();',
    '      if (pr && pr.screen && this._pixiContainer) {',
    '        const g = this._runtimeScene.getGame();',
    '        this._pixiContainer.scale.set(pr.screen.width / g.getGameResolutionWidth(), pr.screen.height / g.getGameResolutionHeight());',
    '      }',
    '      return r;',
    '    };',
    '    for (const c of jogo.getSceneStack()._stack || []) if (c.getRenderer) c.getRenderer().onGameResolutionResized();',
    '  }',
]


def resultado(d):
    return cena(d, 'Resultado')


def tela(d):
    return acha(resultado(d)['events'], 'Tela de resultado')['events'][0]


def voltar(d):
    (e,) = acha(resultado(d)['events'], 'Voltar para o hub')['events']
    (ou,) = [c for c in e['conditions'] if c['type']['value'] == 'BuiltinCommonInstructions::Or']
    return ou


def desempenho_js(d):
    g = acha(folha(d, 'Combate')['events'], 'Desempenho (celular)')
    return next(e for e in g['events'] if e['type'].endswith('JsCode') and 'Desempenho (t220)' in e['inlineCode'][0])


def migra(d):
    ou = voltar(d)
    if not any(s['type']['value'] == 'HasAnyTouchOrMouseStarted' for s in ou['subInstructions']):
        ou['subInstructions'].append(X('HasAnyTouchOrMouseStarted', ''))
    L = tela(d)['inlineCode']
    i = L.index(DICA_VELHA)
    L[i:i + 1] = DICA_NOVA
    tr = next(v for v in d['variables'] if v['name'] == 'traducao_en')
    if not any(any(x['name'] == 'pt' and x['value'] == 'TOQUE PARA CONTINUAR' for x in c['children']) for c in tr['children']):
        tr['children'].append({'type': 'structure', 'children': [
            var(ids, 'traducao_en/toque_continuar', 'en', 'TAP TO CONTINUE'),
            var(ids, 'traducao_en/toque_continuar', 'pt', 'TOQUE PARA CONTINUAR')]})
    # o script de desempenho não tem try: o trecho vai no começo, depois das constantes, dentro de um bloco próprio
    J = desempenho_js(d)['inlineCode']
    k = next(i for i, l in enumerate(J) if l.startswith('const cel ='))
    J[k + 1:k + 1] = ['try {'] + ESCALA + ['} catch (e) { /* fica a correção por quadro do bloco abaixo */ }']


if __name__ == '__main__':
    roda(migra, lambda d: MARCA in json.dumps(desempenho_js(d), ensure_ascii=False), 't271')
