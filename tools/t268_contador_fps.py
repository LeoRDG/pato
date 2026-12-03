"""Tarefa 268: contador de fps pequeno e discreto no canto de baixo à esquerda.
Um texto HTML por cima do jogo (fixo na janela, não pega clique, não entra nas camadas das cenas) que mostra os
quadros que o jogo de fato desenhou, atualizado a cada fps_contador.intervalo s. Aparência na variável global
fps_contador: ativo, tamanho, cor, opacidade, margem, intervalo, fonte. Fica no bloco Desempenho da folha Combate,
então aparece nas cenas com o pato (hubs e fases).
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t268_contador_fps.py
"""
from gd_mig import *

ids = Ids('t268')
MARCA = '// Contador de fps (t268)'

VARS = [('ativo', True), ('tamanho', 11), ('cor', '255;255;255'), ('opacidade', 0.45), ('margem', 6),
        ('intervalo', 0.5), ('fonte', 'monospace')]

JS = [
    'try {',
    '  ' + MARCA + ': quadros desenhados por segundo, num texto pequeno no canto de baixo à esquerda (fps_contador.*).',
    '  const jogo = runtimeScene.getGame();',
    '  const K = jogo.getVariables().get("fps_contador");',
    '  const num = (k) => K.getChild(k).getAsNumber(), txt = (k) => K.getChild(k).getAsString();',
    '  const C = jogo.__fpsContador || (jogo.__fpsContador = { el: null, ini: performance.now(), n: 0, cena: null });',
    '  if (!C.el && typeof document !== "undefined") {',
    '    C.el = document.createElement("div");',
    '    C.el.style.cssText = "position:fixed;left:0;bottom:0;pointer-events:none;user-select:none;z-index:2147483647;white-space:pre";',
    '    document.body.appendChild(C.el);',
    '  }',
    '  if (C.el) {',
    '    // nas cenas sem o contador (menu, vitória) ele some; volta na primeira cena que roda isto',
    '    if (C.cena !== runtimeScene) {',
    '      C.cena = runtimeScene;',
    '      const cena = runtimeScene;',
    '      const some = () => { if (jogo.getSceneStack().getCurrentScene() !== cena && C.cena === cena) C.el.style.display = "none"; else if (C.cena === cena) requestAnimationFrame(some); };',
    '      requestAnimationFrame(some);',
    '    }',
    '    const ativo = K.getChild("ativo").getAsBoolean();',
    '    C.el.style.display = ativo ? "block" : "none";',
    '    const agora = performance.now();',
    '    C.n++;',
    '    const t = agora - C.ini;',
    '    if (ativo && t >= Math.max(0.1, num("intervalo")) * 1000) {',
    '      const c = txt("cor").split(";").map(Number);',
    '      const s = C.el.style;',
    '      s.font = num("tamanho") + "px " + txt("fonte");',
    '      s.color = "rgb(" + (c[0] | 0) + "," + (c[1] | 0) + "," + (c[2] | 0) + ")";',
    '      s.opacity = String(num("opacidade"));',
    '      s.left = num("margem") + "px";',
    '      s.bottom = num("margem") + "px";',
    '      C.el.textContent = Math.round((1000 * C.n) / t) + " fps";',
    '      C.ini = agora;',
    '      C.n = 0;',
    '    } else if (t > 2000) {',
    '      C.ini = agora;',
    '      C.n = 0;',
    '    }',
    '  }',
    '} catch (e) { /* sem contador: o jogo continua */ }',
]


def bloco(d):
    return acha(folha(d, 'Combate')['events'], 'Desempenho (celular)')


def migra(d):
    if not any(v['name'] == 'fps_contador' for v in d['variables']):
        d['variables'].append({'name': 'fps_contador', 'persistentUuid': ids('var/fps_contador'), 'type': 'structure',
                               'children': []})
    K = next(v for v in d['variables'] if v['name'] == 'fps_contador')
    poe_vars(ids, K['children'], 'fps_contador', VARS)
    bloco(d)['events'].append({'type': 'BuiltinCommonInstructions::JsCode', 'inlineCode': JS, 'parameterObjects': '',
                               'useStrict': True, 'eventsSheetExpanded': False})


if __name__ == '__main__':
    roda(migra, lambda d: MARCA in json.dumps(bloco(d), ensure_ascii=False), 't268')
