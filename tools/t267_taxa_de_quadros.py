"""Tarefa 267: o jogo não fica mais em câmera lenta em monitor de 75, 100, 144 ou 165 Hz, nem em PC que não segura 60 fps.
O projeto tem maxFPS 60 e minFPS 60. O limite de 60 só deixa passar um quadro quando já se passaram uns 15 ms, mas o
navegador só chama o jogo nos quadros do monitor: a 144 Hz o quadro do jogo sai a cada 20,8 ms (3 quadros do monitor),
o minFPS corta esse passo para 16,7 ms e o jogo anda a 80% da velocidade (75 Hz: 62%; 100 Hz: 83%; 165 Hz: 92%).
Num PC que não segura 60 fps acontece o mesmo.
Agora, no PC (o celular continua com fps_max_celular / fps_min_celular):
- a cada cena nova o jogo mede o monitor (requestAnimationFrame) e o limite de quadros vira o maior divisor exato da
  taxa do monitor que fica em pelo menos desempenho.fps_alvo (60): 60 Hz -> 60, 75 -> 75, 120 -> 60, 144 -> 72,
  165 -> 82,5, 240 -> 60. Assim cada quadro do jogo cai num quadro do monitor e nenhum passa de 1/60 s;
- a cada desempenho.fps_janela (2 s) mede os quadros que o jogo de fato desenhou e o minFPS vira essa taxa vezes
  desempenho.fps_folga (0.9), entre desempenho.fps_min_piso (30) e o minFPS do projeto (60). Num PC que segura a
  taxa nada muda; num que cai para 45 fps o tempo continua certo (delta time) em vez de virar câmera lenta.
- desempenho.fps_auto falso desliga tudo (volta para o maxFPS/minFPS do projeto). desempenho.fps_monitor e
  desempenho.fps_medido mostram o que foi medido (só leitura, para depurar).
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t267_taxa_de_quadros.py
"""
from gd_mig import *

ids = Ids('t267')
MARCA = '// Taxa de quadros (t267)'

VARS = [('fps_auto', True), ('fps_alvo', 60), ('fps_min_piso', 30), ('fps_janela', 2), ('fps_folga', 0.9),
        ('fps_monitor', 0), ('fps_medido', 0)]

JS = [
    'try {',
    '  ' + MARCA + ': limite de quadros num divisor exato do monitor e minFPS que acompanha o que o PC consegue.',
    '  // Números em desempenho.fps_*. O celular fica com o bloco de cima (fps_max_celular / fps_min_celular).',
    '  const jogo = runtimeScene.getGame();',
    '  const D = jogo.getVariables().get("desempenho");',
    '  const num = (k) => D.getChild(k).getAsNumber(), bol = (k) => D.getChild(k).getAsBoolean();',
    '  const P = jogo.getGameData().properties;',
    '  const F = jogo.__fps || (jogo.__fps = { cena: null, hz: 0, medindo: false, ultimo: 0, soma: 0, n: 0 });',
    '  const cel = gdjs.evtTools.common.isMobile() || bol("forcar_celular");',
    '  if (cel) {',
    '    // nada a fazer: o bloco do celular já define os dois limites',
    '  } else if (!bol("fps_auto")) {',
    '    jogo.setMaximumFps(P.maxFPS);',
    '    jogo._minFPS = P.minFPS;',
    '  } else {',
    '    // taxa do monitor: mediana dos intervalos do requestAnimationFrame, medida de novo a cada cena',
    '    if (F.cena !== runtimeScene && !F.medindo) {',
    '      F.cena = runtimeScene;',
    '      F.medindo = true;',
    '      const d = [];',
    '      let ant = 0;',
    '      const passo = (t) => {',
    '        if (ant) d.push(t - ant);',
    '        ant = t;',
    '        if (d.length < 90) { requestAnimationFrame(passo); return; }',
    '        d.sort((a, b) => a - b);',
    '        const med = d[d.length >> 1];',
    '        if (med > 0) F.hz = 1000 / med;',
    '        F.medindo = false;',
    '        D.getChild("fps_monitor").setNumber(Math.round(F.hz));',
    '      };',
    '      requestAnimationFrame(passo);',
    '    }',
    '    // limite de quadros: hz / n, o maior que ainda fica em pelo menos fps_alvo (folga para monitor de 59,94 / 119,8 Hz)',
    '    if (F.hz > 0) {',
    '      const n = Math.max(1, Math.floor(F.hz / Math.max(1, num("fps_alvo")) + 0.05));',
    '      jogo.setMaximumFps(F.hz / n);',
    '    }',
    '    // minFPS: a taxa que o jogo de fato desenhou (quadros parados por carregamento ou aba escondida ficam de fora)',
    '    const agora = performance.now();',
    '    if (F.ultimo) {',
    '      const dt = agora - F.ultimo;',
    '      if (dt < 250) { F.soma += dt; F.n++; }',
    '    }',
    '    F.ultimo = agora;',
    '    if (F.n > 0 && F.soma >= num("fps_janela") * 1000) {',
    '      const fps = (1000 * F.n) / F.soma;',
    '      F.soma = 0;',
    '      F.n = 0;',
    '      D.getChild("fps_medido").setNumber(Math.round(fps));',
    '      jogo._minFPS = Math.max(num("fps_min_piso"), Math.min(P.minFPS, Math.floor(fps * num("fps_folga"))));',
    '    }',
    '  }',
    '} catch (e) { /* sem medida: ficam os limites do projeto */ }',
]


def bloco(d):
    return acha(folha(d, 'Combate')['events'], 'Desempenho (celular)')


def migra(d):
    desempenho = next(v for v in d['variables'] if v['name'] == 'desempenho')
    poe_vars(ids, desempenho['children'], 'desempenho', VARS)
    bloco(d)['events'].append({'type': 'BuiltinCommonInstructions::JsCode', 'inlineCode': JS, 'parameterObjects': '',
                               'useStrict': True, 'eventsSheetExpanded': False})


if __name__ == '__main__':
    roda(migra, lambda d: MARCA in json.dumps(bloco(d), ensure_ascii=False), 't267')
