"""Tarefa 262: lente gravitacional de verdade nos buracos do Juízo (pedido do usuário: horizonte de eventos real).
Um shader (PIXI.Filter, instalado por um evento JavaScript no fim do grupo Juízo: o feixe) nas camadas Fundo e Estrelas:
- Buraco negro, lente convergente: o pixel a uma distância r do centro mostra o fundo que está em r - Re²/r (Re = raio
  do buraco * juizo_lente_einstein), então a luz das estrelas atrás contorna o horizonte e vira um anel (anel de
  Einstein, com a imagem invertida do lado de dentro). Dentro do horizonte é preto no Fundo e as estrelas somem
  (juizo_lente_sombra). Um anel de fótons fino e quente logo fora da borda, só na camada Estrelas: juizo_anel_forca,
  juizo_anel_pos (em raios), juizo_anel_larg (em raios), juizo_anel_cor.
- Buraco branco, lente divergente (o espelho): o pixel mostra o fundo em r + Rb²/r (Rb = raio * juizo_branco_lente),
  empurrando o céu para fora em volta do miolo branco.
- As duas crescem com o buraco (juizo_negro_e, juizo_branco_e) e seguem a posição puxada (juizo_*_ox/oy). Fora do
  Juízo o filtro fica desligado.
- Fora da tela a amostra é presa na borda (não aparece o céu claro nas beiradas).
- A lente antiga (BulgePinch "Lente negra") é desligada para não somar as duas distorções.
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t262_lente_gravitacional.py
"""
from gd_mig import *

ids = Ids('t262')
VARS_DEUS = [('juizo_lente_einstein', 1.8), ('juizo_lente_sombra', 1), ('juizo_anel_forca', 0.9),
             ('juizo_anel_pos', 1.1), ('juizo_anel_larg', 0.07), ('juizo_anel_cor', '255;220;170'),
             ('juizo_branco_lente', 1.4)]
MARCA = '// Lente gravitacional dos buracos do Juízo (t262)'

FRAG = r'''
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
varying vec2 vTextureCoord;
uniform sampler2D uSampler;
uniform vec4 inputSize;
uniform vec4 outputFrame;
uniform vec2 negro;
uniform float negroR;
uniform float negroK;
uniform vec2 branco;
uniform float brancoR;
uniform float brancoK;
uniform float einstein;
uniform float brancoLente;
uniform float sombra;
uniform float anelForca;
uniform float anelPos;
uniform float anelLarg;
uniform vec3 anelCor;
uniform float fundo;

vec4 amostra(vec2 s) {
  vec2 uv = (s - outputFrame.xy) * inputSize.zw;
  vec2 lim = outputFrame.zw * inputSize.zw;
  uv = clamp(uv, vec2(0.0), lim - inputSize.zw);
  return texture2D(uSampler, uv);
}

void main() {
  vec2 s = vTextureCoord * inputSize.xy + outputFrame.xy;
  vec2 d = s - negro;
  float r2 = max(dot(d, d), 1.0);
  float re = negroR * einstein;
  vec2 db = s - branco;
  float rb2 = max(dot(db, db), 1.0);
  float rb = brancoR * brancoLente;
  vec2 fonte = s - d * (re * re * negroK / r2) + db * (rb * rb * brancoK / rb2);
  vec4 c = amostra(fonte);
  float r = sqrt(r2);
  float R = max(negroR, 1.0);
  float dentro = (1.0 - smoothstep(R * 0.97, R * 1.03, r)) * sombra * negroK;
  c = mix(c, vec4(0.0, 0.0, 0.0, fundo), clamp(dentro, 0.0, 1.0));
  float x = (r / R - anelPos) / anelLarg;
  float anel = clamp(anelForca * negroK * exp(-x * x) * (1.0 - fundo), 0.0, 1.0);
  c.rgb = min(c.rgb + anelCor * anel, vec3(1.0));
  c.a = max(c.a, anel);
  gl_FragColor = c;
}
'''

JS = [
    MARCA + ': shader nas camadas Fundo e Estrelas. Números nas variáveis do Deus (juizo_lente_einstein, juizo_lente_sombra, juizo_anel_forca/pos/larg/cor, juizo_branco_lente).',
    'const deus = runtimeScene.getObjects("deus")[0];',
    'const cache = runtimeScene.__lenteBuracos || (runtimeScene.__lenteBuracos = {});',
    'if (!cache.filtros) {',
    '  const frag = ' + json.dumps(FRAG) + ';',
    '  cache.filtros = ["Fundo", "Estrelas"].map((nome, i) => {',
    '    const f = new PIXI.Filter(undefined, frag, {',
    '      negro: [0, 0], negroR: 0, negroK: 0, branco: [0, 0], brancoR: 0, brancoK: 0, einstein: 1, brancoLente: 1,',
    '      sombra: 1, anelForca: 0, anelPos: 1, anelLarg: 1, anelCor: [1, 1, 1], fundo: i === 0 ? 1 : 0,',
    '    });',
    '    f.padding = 0;',
    '    f.enabled = false;',
    '    const c = runtimeScene.getLayer(nome).getRenderer().getRendererObject();',
    '    c.filters = (c.filters || []).concat(f);',
    '    return f;',
    '  });',
    '}',
    'const v = deus ? deus.getVariables() : null;',
    'const ativo = !!v && v.get("juizo_ativo").getAsBoolean() && !v.get("morto").getAsBoolean();',
    'for (const f of cache.filtros) f.enabled = ativo;',
    'if (!ativo) return;',
    'const n = k => v.get(k).getAsNumber();',
    'const tela = runtimeScene.getGame().getRenderer().getPIXIRenderer().screen;',
    'const z = runtimeScene.getLayer("").getCameraZoom();',
    'const cor = v.get("juizo_anel_cor").getAsString().split(";").map(x => Number(x) / 255);',
    'const tamNegro = n("juizo_buraco_tam_ini") + (1 - n("juizo_buraco_tam_ini")) * n("juizo_negro_e");',
    'const brancoAtivo = v.get("juizo_branco_ativo").getAsBoolean();',
    'for (const f of cache.filtros) {',
    '  const u = f.uniforms;',
    '  u.negro = [tela.width / 2 + n("juizo_negro_ox") * z, tela.height / 2 + n("juizo_negro_oy") * z];',
    '  u.negroR = n("juizo_buraco_raio") * tamNegro * z;',
    '  u.negroK = n("juizo_negro_e");',
    '  u.branco = [tela.width / 2 + n("juizo_branco_ox") * z, tela.height / 2 + n("juizo_branco_oy") * z];',
    '  u.brancoR = n("juizo_buraco_raio") * n("juizo_branco_s") * z;',
    '  u.brancoK = brancoAtivo ? n("juizo_branco_e") : 0;',
    '  u.einstein = n("juizo_lente_einstein");',
    '  u.brancoLente = n("juizo_branco_lente");',
    '  u.sombra = n("juizo_lente_sombra");',
    '  u.anelForca = n("juizo_anel_forca");',
    '  u.anelPos = n("juizo_anel_pos");',
    '  u.anelLarg = Math.max(0.001, n("juizo_anel_larg"));',
    '  u.anelCor = cor;',
    '}',
]


def grupo_juizo(d):
    return acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')


def migra(d):
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', VARS_DEUS)
    j = grupo_juizo(d)
    # a lente antiga sai: o BulgePinch "Lente negra" não é mais ligado durante o Juízo
    n = 0
    for e in todos(j['events']):
        for a in e.get('actions', []):
            if a['type']['value'] == 'EnableLayerEffect' and a['parameters'][2] == '"Lente negra"' and a['parameters'][3] == 'yes':
                a['parameters'][3] = 'no'
                n += 1
    assert n == 2, n
    j['events'].append({'type': 'BuiltinCommonInstructions::JsCode', 'inlineCode': JS, 'parameterObjects': '',
                        'useStrict': True, 'eventsSheetExpanded': False})


def aplicada(d):
    return any(e['type'].endswith('JsCode') and MARCA in '\n'.join(e['inlineCode']) for e in grupo_juizo(d)['events'])


if __name__ == '__main__':
    roda(migra, aplicada, 't262')
