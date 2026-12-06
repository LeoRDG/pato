"""Tarefa 281: as estrelas não ficam mais em blocos. O jogo usa scaleMode "nearest" (pixel art), então as imagens pequenas
(9 e 15 px) viravam quadradões ao serem ampliadas. As imagens agora são grandes (72 e 120 px, tools/arte_estrelas_redondas.py),
o tamanho na tela é multiplicado por deus.estrela_img_k (0.125, o inverso dessa ampliação) e um evento JavaScript liga a
filtragem suave (LINEAR) só nessas duas texturas, sem mexer no resto do jogo.
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t281_estrelas_suaves.py
"""
from gd_mig import *

ids = Ids('t281')
JS = '''const im = runtimeScene.getGame().getImageManager();
for (const n of ["estrela_p", "estrela_g"]) {
  const t = im.getPIXITexture("assets/paraiso/deus/" + n + ".png");
  const b = t && t.baseTexture;
  if (b && b.scaleMode !== PIXI.SCALE_MODES.LINEAR) b.scaleMode = PIXI.SCALE_MODES.LINEAR;
}
'''


def tem(e, tipo, *inicio):
    return any(a['type']['value'] == tipo and a['parameters'][:len(inicio)] == list(inicio) for a in e.get('actions', []))


def migra(d):
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', [('estrela_img_k', 0.125)])
    g = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')
    (cria,) = [e for e in todos(g['events']) if tem(e, 'Create', '', 'estrela')]
    (esc,) = [x for x in cria['actions'] if x['type']['value'].endswith('SetValue') and x['parameters'][:2] == ['estrela', 'Scale']]
    esc['parameters'][3] += ' * deus.estrela_img_k'
    g['events'].insert(0, {'type': 'BuiltinCommonInstructions::JsCode', 'inlineCode': JS, 'parameterObjects': '', 'useStrict': True,
                           'eventsSheetExpanded': False})


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'estrela_img_k' for v in objeto(d, 'deus')['variables']), 't281')
