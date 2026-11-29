"""Tarefa 226: o jogo encolhia para o canto de cima à esquerda no celular.

No celular o PIXI desenha num buffer menor (desempenho.resolucao_celular, t220). Quando a resolução do jogo muda
(entrar na tela cheia, girar o aparelho, a barra do navegador sumir), o GDevelop refaz a escala da cena como
largura do buffer / largura do jogo; com o buffer em resolucao_celular essa conta dá resolucao_celular (0,7) em vez de 1,
e a cena inteira passa a ser desenhada em 70% do tamanho, no canto de cima à esquerda, com o quadro antigo em volta.
O código de desempenho (que roda todo quadro, depois do aviso de resolução e antes do desenho) passa a manter essa
escala em 1 quando muda a resolução do desenho.
Rodar uma vez:  python3 tools/t226_escala_resolucao_celular.py
"""
from gd_mig import *

ANCORA = '    r.resize(jogo.getGameResolutionWidth(), jogo.getGameResolutionHeight());'
NOVO = [
    '  // o GDevelop refaz a escala da cena (largura do buffer / largura do jogo) quando a resolução do jogo muda;',
    '  // com o buffer reduzido isso daria resolucao_celular e encolheria a cena para o canto: a escala fica em 1',
    '  const cena = runtimeScene.getRenderer().getPIXIContainer();',
    '  if (r && res > 0 && (cena.scale.x !== 1 || cena.scale.y !== 1)) cena.scale.set(1, 1);',
]


def acha_js(d):
    for f in d['externalEvents'] + d['layouts']:
        for e in todos(f['events']):
            if e.get('type') == 'BuiltinCommonInstructions::JsCode' and ANCORA in e['inlineCode']:
                yield e


def migra(d):
    (e,) = list(acha_js(d))
    c = e['inlineCode']
    i = c.index(ANCORA)
    assert c[i + 1] == '  }', c[i + 1]
    c[i + 2:i + 2] = NOVO


if __name__ == '__main__':
    roda(migra, lambda d: any(NOVO[2] in e['inlineCode'] for e in acha_js(d)), 't226')
