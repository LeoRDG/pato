"""Tarefa 246: placas de tutorial no Hub (o primeiro, o do Inferno).
1. Dois objetos de texto globais: tutorial_tecla (a tecla, grande) e tutorial_texto (o que ela faz, menor). Cada
   instância tem as variáveis pc e celular com o texto de cada um; no celular (toque.ativo) vale o do celular.
2. Instâncias no Hub, numa fileira na parede: andar, pulo, dash e mira em cima dos pedestais, o mercador em cima
   dele e os portais em cima dos portais. A posição no editor é o CENTRO da placa (o evento centraliza o texto nela),
   então dá para mover e trocar os textos direto no GDevelop.
3. Evento "Tutorial do hub" (folha Hubs): texto conforme pc/celular, centralizado, com cor, tamanho e opacidade da
   variável global tutorial.* (cor_tecla, cor_texto, tam_tecla, tam_texto, opacidade).
Rodar uma vez:  python3 tools/t246_tutorial_hub.py
"""
import copy
from gd_mig import *

ids = Ids('t246')
GRUPO = 'Tutorial do hub'

VARS = [
    ('cor_tecla', '232;186;84'),    # o mesmo ouro da interface (ui_cor_ouro)
    ('cor_texto', '244;234;210'),   # creme
    ('tam_tecla', 40),
    ('tam_texto', 24),
    ('opacidade', 235),
]

Y_TECLA, Y_TEXTO = 400, 452
# (centro x, pc tecla, pc texto, celular tecla, celular texto). No celular a linha grande é a ação e a pequena o
# controle: os nomes dos controles de toque são longos demais para a linha grande.
PLACAS = [
    (-160, 'A   D', 'ANDAR', 'ANDAR', 'ANALOGICO ESQUERDO'),
    (160, 'ESPACO', 'PULO DUPLO', 'PULO DUPLO', 'BOTAO DE PULO'),
    (490, 'SHIFT', 'DASH', 'DASH', 'BOTAO DE DASH'),
    (820, 'MOUSE', 'MIRAR E ATIRAR', 'MIRA E TIRO', 'ANALOGICO DIREITO'),
    (1220, 'E', 'MERCADOR', 'MERCADOR', 'BOTAO USAR'),
    (1930, 'E', 'ENTRAR NO PORTAL', 'PORTAIS', 'BOTAO USAR'),
]

JS = r'''// Tutorial do hub (t246): placas tutorial_tecla / tutorial_texto. O texto vem das variáveis pc e celular de cada
// instância (celular quando toque.ativo); a posição do editor é o centro da placa. Números e cores em tutorial.*
const V = runtimeScene.getGame().getVariables();
const T = V.get("tutorial");
const celular = V.get("toque").getChild("ativo").getAsBoolean();
const op = T.getChild("opacidade").getAsNumber();
for (const [nome, cor, tam] of [["tutorial_tecla", "cor_tecla", "tam_tecla"], ["tutorial_texto", "cor_texto", "tam_texto"]]) {
  for (const o of runtimeScene.getObjects(nome)) {
    const v = o.getVariables();
    if (o.__cx === undefined) o.__cx = o.getX();
    const s = v.get(celular ? "celular" : "pc").getAsString();
    if (o.getText() !== s) o.setText(s);
    o.setCharacterSize(T.getChild(tam).getAsNumber());
    o.setColor(T.getChild(cor).getAsString());
    o.setOpacity(op);
    o.setX(o.__cx - o.getWidth() / 2);
  }
}'''


def texto(nome, tam):
    base = copy.deepcopy(objeto(D, 'arma_dica'))
    base.update(name=nome, persistentUuid=ids('obj/' + nome), string='', characterSize=tam)
    base['content'].update(text='', characterSize=tam)
    base['variables'] = [var(ids, nome, 'pc', ''), var(ids, nome, 'celular', '')]
    return base


def migra(d):
    global D
    D = d
    lista = d['variables']
    t = next((v for v in lista if v['name'] == 'tutorial'), None)
    if t is None:
        t = {'name': 'tutorial', 'persistentUuid': ids('var/tutorial'), 'type': 'structure', 'children': []}
        lista.append(t)
    poe_vars(ids, t['children'], 'tutorial', VARS)

    poe_objeto(d, texto('tutorial_tecla', 40), 'hud/tutorial')
    poe_objeto(d, texto('tutorial_texto', 24), 'hud/tutorial')

    hub = cena(d, 'Hub')
    z = next(i['zOrder'] for i in hub['instances'] if i['name'] == 'trader') - 10
    for k, (x, pt, px, ct, cx) in enumerate(PLACAS):
        for nome, y, a, b in (('tutorial_tecla', Y_TECLA, pt, ct), ('tutorial_texto', Y_TEXTO, px, cx)):
            hub['instances'].append(inst(ids, nome, f'{nome}/{k}', x, y, z, variaveis=[
                var(ids, f'{nome}/{k}', 'pc', a), var(ids, f'{nome}/{k}', 'celular', b)]))

    js = {'type': 'BuiltinCommonInstructions::JsCode', 'inlineCode': JS.split('\n'), 'parameterObjects': '',
          'useStrict': True, 'eventsSheetExpanded': False}
    folha(d, 'Hubs')['events'].append(grupo(GRUPO, [ev([X('BuiltinCommonInstructions::CompareNumbers',
                                                         'SceneInstancesCount(tutorial_tecla)', '>', '0')], [], [js])]))


if __name__ == '__main__':
    roda(migra, lambda d: any(e.get('name') == GRUPO for e in folha(d, 'Hubs')['events']), 't246')
