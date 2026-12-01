"""Tarefa 263: os buracos do Juízo bem visíveis (pedido do usuário: "quase não dá para notar").
O shader da t262 ganha luz própria, só na camada Estrelas (que tem bloom):
- Buraco negro: disco de acreção inclinado, quente e girando (estilo Gargantua). A metade da frente passa na frente da
  sombra; a de trás some atrás dela; e a luz da metade de trás curvada pela gravidade vira um halo em volta da sombra.
  Um lado mais forte que o outro (efeito Doppler). Números nas variáveis do Deus: juizo_disco_forca, juizo_disco_inc
  (achatamento), juizo_disco_dentro / juizo_disco_fora (em raios do buraco), juizo_disco_giro, juizo_disco_doppler,
  juizo_disco_halo, juizo_disco_quente / juizo_disco_frio (cores).
- Buraco branco: raios de luz saindo do miolo, correndo para fora: juizo_jato_forca, juizo_jato_vel, juizo_jato_raios,
  juizo_jato_alcance (em raios), juizo_jato_cor.
- O disco preto desenhado do negro (juizo_negro) não é mais preenchido, porque cobriria a frente do disco: a sombra
  agora é do shader. O anel do clarão do horizonte continua.
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t263_disco_de_acrecao.py
"""
from gd_mig import *

ids = Ids('t263')
VARS_DEUS = [('juizo_disco_forca', 0.3), ('juizo_disco_inc', 0.22), ('juizo_disco_dentro', 1.5),
             ('juizo_disco_fora', 3), ('juizo_disco_giro', 1.2), ('juizo_disco_doppler', 0.6),
             ('juizo_disco_halo', 0.25), ('juizo_disco_quente', '255;240;210'), ('juizo_disco_frio', '255;110;30'),
             ('juizo_jato_forca', 0.2), ('juizo_jato_vel', 0.8), ('juizo_jato_raios', 24), ('juizo_jato_alcance', 1.6),
             ('juizo_jato_cor', '200;230;255')]
MARCA = '// Lente gravitacional dos buracos do Juízo (t262)'
MARCA_263 = '// t263: disco de acreção no negro e jatos de luz no branco'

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
uniform float tempo;
uniform float discoForca;
uniform float discoInc;
uniform float discoDentro;
uniform float discoFora;
uniform float discoGiro;
uniform float discoDoppler;
uniform float discoHalo;
uniform vec3 discoQuente;
uniform vec3 discoFrio;
uniform float jatoForca;
uniform float jatoVel;
uniform float jatoRaios;
uniform float jatoAlcance;
uniform vec3 jatoCor;

const float PI = 3.14159265;

vec4 amostra(vec2 s) {
  vec2 uv = (s - outputFrame.xy) * inputSize.zw;
  vec2 lim = outputFrame.zw * inputSize.zw;
  uv = clamp(uv, vec2(0.0), lim - inputSize.zw);
  return texture2D(uSampler, uv);
}

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

// ruído periódico em x (período P células), para dar a volta no ângulo sem emenda
float ruidoP(vec2 p, float P) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float x0 = mod(i.x, P);
  float x1 = mod(i.x + 1.0, P);
  float a = hash(vec2(x0, i.y));
  float b = hash(vec2(x1, i.y));
  float c = hash(vec2(x0, i.y + 1.0));
  float d = hash(vec2(x1, i.y + 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbmP(vec2 p, float P) {
  float v = 0.0;
  float a = 0.5;
  for (int i = 0; i < 4; i++) {
    v += a * ruidoP(p, P);
    p *= 2.0;
    P *= 2.0;
    a *= 0.5;
  }
  return v;
}

// textura girando em volta (ang em radianos, rr em raios), sem emenda
float redemoinho(float ang, float rr, float giro, float celulas) {
  float x = (ang / (2.0 * PI) + 0.5) * celulas + giro * celulas;
  return fbmP(vec2(x, rr * 3.0), celulas);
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

  if (fundo < 0.5) {
    vec3 luz = vec3(0.0);
    // ---- buraco negro: anel de fótons, disco de acreção e halo
    vec2 q = d / R;
    float rq = r / R;
    float x = (rq - anelPos) / anelLarg;
    luz += anelCor * anelForca * exp(-x * x);
    if (negroK > 0.0) {
      // disco no plano inclinado: y achatado por discoInc
      vec2 pl = vec2(q.x, q.y / discoInc);
      float rr = length(pl);
      float ang = atan(pl.y, pl.x);
      float giro = tempo * discoGiro / pow(max(rr, 0.5), 1.5);
      float faixa = smoothstep(discoDentro * 0.85, discoDentro, rr) * (1.0 - smoothstep(discoFora * 0.65, discoFora, rr));
      float tex = redemoinho(ang, rr, giro / (2.0 * PI), 16.0);
      float doppler = max(0.0, 1.0 + discoDoppler * (pl.x / max(rr, 0.001)));
      float I = faixa * (0.25 + 1.1 * tex * tex) * pow(discoDentro / max(rr, discoDentro), 1.4) * doppler;
      // a metade de trás (acima, q.y < 0) some atrás da sombra
      float visivel = q.y > 0.0 ? 1.0 : smoothstep(0.97, 1.05, rq);
      // halo: a luz da metade de trás curvada em volta da sombra
      float angT = atan(q.y, q.x);
      float halo = smoothstep(1.0, 1.08, rq) * (1.0 - smoothstep(1.2, 1.75, rq))
        * (0.35 + 0.9 * redemoinho(angT, rq, tempo * discoGiro / (2.0 * PI), 16.0))
        * max(0.0, 1.0 + discoDoppler * q.x / max(rq, 0.001)) * discoHalo;
      float E = (I * visivel + halo) * discoForca;
      luz += mix(discoFrio, discoQuente, clamp(E * 0.8, 0.0, 1.0)) * E;
    }
    luz *= negroK;
    // ---- buraco branco: raios de luz correndo para fora
    if (brancoK > 0.0) {
      vec2 qb = db / max(brancoR, 1.0);
      float rqb = length(qb);
      float angB = atan(qb.y, qb.x);
      float raio = fbmP(vec2((angB / (2.0 * PI) + 0.5) * jatoRaios, rqb * 1.2 - tempo * jatoVel), jatoRaios);
      float cai = smoothstep(0.9, 1.1, rqb) * exp(-(rqb - 1.0) / max(jatoAlcance, 0.01));
      luz += jatoCor * jatoForca * brancoK * cai * (0.25 + 1.6 * pow(raio, 3.0));
    }
    float a = clamp(max(max(luz.r, luz.g), luz.b), 0.0, 1.0);
    c.rgb = min(c.rgb + luz, vec3(1.0));
    c.a = max(c.a, a);
  }
  gl_FragColor = c;
}
'''


def cor(nome):
    return f'v.get("{nome}").getAsString().split(";").map(x => Number(x) / 255)'


JS = [
    MARCA + ': shader nas camadas Fundo e Estrelas. Números nas variáveis do Deus (juizo_lente_einstein, '
            'juizo_lente_sombra, juizo_anel_forca/pos/larg/cor, juizo_branco_lente).',
    MARCA_263 + ' (juizo_disco_*, juizo_jato_*), só na camada Estrelas.',
    'const deus = runtimeScene.getObjects("deus")[0];',
    'const cache = runtimeScene.__lenteBuracos || (runtimeScene.__lenteBuracos = {});',
    'if (!cache.filtros) {',
    '  const frag = ' + json.dumps(FRAG) + ';',
    '  cache.filtros = ["Fundo", "Estrelas"].map((nome, i) => {',
    '    const f = new PIXI.Filter(undefined, frag, {',
    '      negro: [0, 0], negroR: 0, negroK: 0, branco: [0, 0], brancoR: 0, brancoK: 0, einstein: 1, brancoLente: 1,',
    '      sombra: 1, anelForca: 0, anelPos: 1, anelLarg: 1, anelCor: [1, 1, 1], fundo: i === 0 ? 1 : 0, tempo: 0,',
    '      discoForca: 0, discoInc: 1, discoDentro: 1, discoFora: 2, discoGiro: 0, discoDoppler: 0, discoHalo: 0,',
    '      discoQuente: [1, 1, 1], discoFrio: [1, 1, 1], jatoForca: 0, jatoVel: 0, jatoRaios: 1, jatoAlcance: 1,',
    '      jatoCor: [1, 1, 1],',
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
    'const tamNegro = n("juizo_buraco_tam_ini") + (1 - n("juizo_buraco_tam_ini")) * n("juizo_negro_e");',
    'const brancoAtivo = v.get("juizo_branco_ativo").getAsBoolean();',
    'const tempo = runtimeScene.getTimeManager().getTimeFromStart() / 1000;',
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
    f'  u.anelCor = {cor("juizo_anel_cor")};',
    '  u.tempo = tempo;',
    '  u.discoForca = n("juizo_disco_forca");',
    '  u.discoInc = Math.max(0.01, n("juizo_disco_inc"));',
    '  u.discoDentro = n("juizo_disco_dentro");',
    '  u.discoFora = n("juizo_disco_fora");',
    '  u.discoGiro = n("juizo_disco_giro");',
    '  u.discoDoppler = n("juizo_disco_doppler");',
    '  u.discoHalo = n("juizo_disco_halo");',
    f'  u.discoQuente = {cor("juizo_disco_quente")};',
    f'  u.discoFrio = {cor("juizo_disco_frio")};',
    '  u.jatoForca = n("juizo_jato_forca");',
    '  u.jatoVel = n("juizo_jato_vel");',
    '  u.jatoRaios = Math.max(1, Math.round(n("juizo_jato_raios")));',
    '  u.jatoAlcance = n("juizo_jato_alcance");',
    f'  u.jatoCor = {cor("juizo_jato_cor")};',
    '}',
]


def grupo_juizo(d):
    return acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')


def migra(d):
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', VARS_DEUS)
    j = grupo_juizo(d)
    (js,) = [e for e in j['events'] if e['type'].endswith('JsCode') and MARCA in '\n'.join(e['inlineCode'])]
    js['inlineCode'] = JS
    # o disco preto desenhado não é mais preenchido (cobriria a frente do disco de acreção)
    (preto,) = [a for e in todos(j['events']) for a in e.get('actions', [])
                if a['type']['value'] == 'PrimitiveDrawing::FillOpacity' and a['parameters'][0] == 'juizo_negro']
    assert preto['parameters'][2] == 'deus.juizo_buraco_op * deus.juizo_negro_k', preto['parameters'][2]
    preto['parameters'][2] = '0'


def aplicada(d):
    return any(e['type'].endswith('JsCode') and MARCA_263 in '\n'.join(e['inlineCode']) for e in grupo_juizo(d)['events'])


if __name__ == '__main__':
    roda(migra, aplicada, 't263')
