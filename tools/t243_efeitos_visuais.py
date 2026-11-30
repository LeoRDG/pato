"""Tarefa 243: efeitos visuais (game feel). Todos os números ficam na variável global efeitos.*.

1. Clarão no inimigo ao levar dano: efeito "Clarao" (HslAdjustment, lightness) em todo objeto do grupo Inimigo,
   desligado; liga por efeitos.flash_dano_dur (morte: morte_flash_dur) com efeitos.flash_dano_luz. Não briga com o
   "Brilho" (Brightness) que pisca no aviso de ataque.
2. Parada curta (hitstop): a escala de tempo vai a efeitos.hitstop_escala por hitstop_morte (inimigo morre),
   hitstop_golpe (um inimigo perde hitstop_golpe_dano ou mais de vida num quadro: sniper, explosão da lança) ou
   hitstop_chefe (morre um chefe_final ou um chefe muda de fase). Medida em tempo real; se outra coisa mudou a escala
   (a câmera lenta da morte do pato) ela fica; hitstop_espera entre uma parada e outra.
3. Eco do dash: durante o dash, uma cópia do desenho do pato a cada dash_eco_intervalo, tingida com dash_eco_cor, que
   some em dash_eco_vida (começa com dash_eco_opacidade).
4. Transição de cena: ao trocar de cena a tela escurece em transicao_saida (o jogo para enquanto isso, para nenhum
   evento junto do Scene() rodar de novo) e a cena nova clareia em transicao_entrada; cor transicao_cor.
5. Morte do inimigo: morte_burst_qtd jatos extras do sangue dele (o mesmo sangue_<cor> dos acertos), espalhados em
   morte_burst_espalha da caixa e abertos em morte_burst_angulo graus para cima, mais o clarão e a parada. O sumiço
   dos inimigos sem animação "morte" passa a durar efeitos.morte_fade_dur (era 1 s fixo no evento).
6. Amassar e esticar o pato (só no desenho, a máscara não muda): no pouso amassa até squash_pouso (proporcional à
   queda entre squash_queda_min e squash_queda_ref) por squash_dur; no pulo estica stretch_pulo por stretch_dur.
7. Clima no Inferno e no Purgatório: Adjustment "Clima" na camada Fundo (os valores ficam no efeito da camada). Sai no
   celular com desempenho.sem_filtros_celular. Sem bloom: com o cenário claro, brilho não faz sentido.
8. Rastro das balas: uma linha que some atrás de cada projetil (rastro_bala_*) e projetil_inimigo (rastro_inimigo_*),
   do tamanho da velocidade x rastro_bala_tempo (até rastro_bala_max px), desenhada num único Graphics por camada.
9. Efeitos que não faziam nada: sai o MotionBlur de projetil e projetil_inimigo (velocidade 0 = nenhum borrão, mas
   um passe de filtro por bala). O Glow da moeda fica só nas moedas x5/x10 (moeda.mult >= moeda_brilho_mult_min).
10. Sapo ganha a animação "morte" (não tinha: só sumia): os 4 quadros de dano e 8 quadros novos em que ele achata,
    escurece e some (assets/inimigos/purgatorio/sapo/frogger_death_NN.png, gerados aqui a partir do último de dano).
Rodar uma vez:  python3 tools/t243_efeitos_visuais.py
"""
import json, os
from gd_mig import *

ids = Ids('t243')
PASTA_SAPO = 'assets/inimigos/purgatorio/sapo'
N_MORTE_SAPO = 8

VARS = [
    ('flash_dano_dur', 0.07),
    ('flash_dano_luz', 0.8),
    ('morte_flash_dur', 0.12),
    ('morte_fade_dur', 1),
    ('morte_burst_qtd', 3),
    ('morte_burst_espalha', 0.6),
    ('morte_burst_angulo', 120),
    ('hitstop_escala', 0.05),
    ('hitstop_morte', 0.035),
    ('hitstop_golpe', 0.05),
    ('hitstop_golpe_dano', 120),
    ('hitstop_chefe', 0.25),
    ('hitstop_espera', 0.1),
    ('dash_eco_intervalo', 0.035),
    ('dash_eco_vida', 0.2),
    ('dash_eco_opacidade', 0.45),
    ('dash_eco_cor', '255;255;255'),
    ('squash_pouso', 0.22),
    ('squash_queda_min', 300),
    ('squash_queda_ref', 1400),
    ('squash_dur', 0.14),
    ('stretch_pulo', 0.14),
    ('stretch_dur', 0.16),
    ('transicao_saida', 0.25),
    ('transicao_entrada', 0.35),
    ('transicao_cor', '0;0;0'),
    ('rastro_bala_tempo', 0.04),
    ('rastro_bala_max', 120),
    ('rastro_bala_espessura', 3),
    ('rastro_bala_segmentos', 3),
    ('rastro_bala_cor', '255;230;150'),
    ('rastro_bala_opacidade', 0.5),
    ('rastro_inimigo_cor', '255;150;110'),
    ('rastro_inimigo_opacidade', 0.3),
    ('moeda_brilho_mult_min', 5),
]

CLIMA = {
    'Inferno': ({'alpha': 1, 'blue': 0.92, 'brightness': 0.95, 'contrast': 1.06, 'gamma': 1, 'green': 0.96, 'red': 1.04,
                 'saturation': 1.05}),
    'Purgatorio': ({'alpha': 1, 'blue': 1.04, 'brightness': 0.92, 'contrast': 1.06, 'gamma': 1, 'green': 1, 'red': 0.94,
                    'saturation': 0.8}),
}

TRANSICAO = r'''// Transição de cena (t243): ao trocar de cena a tela escurece e a cena nova clareia. Números em efeitos.*
// (transicao_saida, transicao_entrada, transicao_cor). Enquanto escurece os eventos da cena param: o Scene() fica
// pendente e nada que roda junto dele (contadores da corrida, waypoints) roda de novo.
const cena = runtimeScene;
if (!cena.__transicao) {
  const E = cena.getGame().getVariables().get("efeitos");
  const num = (k) => E.getChild(k).getAsNumber();
  const T = cena.__transicao = { ini: performance.now(), saida: null, g: null };
  const pede = cena.requestChange.bind(cena);
  cena.requestChange = function (mudanca, nome) {
    const R = gdjs.SceneChangeRequest;
    if (T.saida) return;   // já está saindo: vale a primeira troca pedida
    if (num("transicao_saida") > 0 && nome && (mudanca === R.REPLACE_SCENE || mudanca === R.CLEAR_SCENES)) {
      T.saida = { mudanca, nome, ini: performance.now(), feita: false };
      return;
    }
    return pede(mudanca, nome);
  };
  T.passo = () => {
    const agora = performance.now();
    let a = 0;
    const ent = num("transicao_entrada");
    if (ent > 0) a = Math.max(0, 1 - (agora - T.ini) / (ent * 1000));
    if (T.saida) {
      const k = (agora - T.saida.ini) / (Math.max(0.001, num("transicao_saida")) * 1000);
      a = Math.max(a, Math.min(1, k));
      if (k >= 1 && !T.saida.feita) { T.saida.feita = true; pede(T.saida.mudanca, T.saida.nome); }
    }
    const camada = cena.getLayer(cena.hasLayer("HUD") ? "HUD" : "");
    if (!T.g) {
      T.g = new PIXI.Graphics();
      T.g.zIndex = 1e9;
      camada.getRenderer().getRendererObject().addChild(T.g);
    }
    const g = T.g;
    g.clear();
    g.visible = a > 0.001;
    if (g.visible) {
      const c = E.getChild("transicao_cor").getAsString().split(";").map(Number);
      const w = camada.getCameraWidth(), h = camada.getCameraHeight();
      g.beginFill(((c[0] & 255) << 16) | ((c[1] & 255) << 8) | (c[2] & 255), a);
      g.drawRect(camada.getCameraX() - w, camada.getCameraY() - h, 2 * w, 2 * h);
      g.endFill();
    }
  };
  const eventos = cena._eventsFunction;
  cena._eventsFunction = function (...args) {
    if (!T.saida) eventos.apply(this, args);
    T.passo();
  };
  T.passo();
}'''

EFEITOS = r'''// Efeitos visuais (t243). Números em efeitos.* (variável global); objects = instâncias do grupo Inimigo.
// Clarão no dano, parada curta (hitstop), sangue extra na morte, eco do dash, pato amassa/estica no desenho,
// rastro das balas e brilho só nas moedas x5/x10.
const cena = runtimeScene, jogo = cena.getGame();
const E = jogo.getVariables().get("efeitos");
const num = (k) => E.getChild(k).getAsNumber();
const cor = (k) => {
  const c = E.getChild(k).getAsString().split(";").map(Number);
  return ((c[0] & 255) << 16) | ((c[1] & 255) << 8) | (c[2] & 255);
};
const D = jogo.getVariables().get("desempenho");
const cel = gdjs.evtTools.common.isMobile() || D.getChild("forcar_celular").getAsBoolean();
const semFiltros = cel && D.getChild("sem_filtros_celular").getAsBoolean();
const tm = cena.getTimeManager();
const dt = tm.getElapsedTime() / 1000;   // segundos de jogo (já com a escala de tempo)
const agora = performance.now();         // tempo real: a parada não pode depender da própria escala
const S = cena.__efeitos || (cena.__efeitos = { t: 0, hsFim: 0, hsUlt: -1e9, hsEscala: 1, ecoT: 0, ecos: [], rastros: {}, pato: null });
S.t += dt;

// clima das camadas (Inferno, Purgatório): fora no celular
if (!S.camadas) {
  S.camadas = true;
  if (semFiltros && cena.hasLayer("Fundo") && cena.getLayer("Fundo").hasEffect("Clima")) {
    cena.getLayer("Fundo").enableEffect("Clima", false);
  }
}

// parada curta
if (S.hsFim && agora >= S.hsFim) {
  if (tm.getTimeScale() === S.hsEscala) tm.setTimeScale(1);   // se outra coisa mudou a escala, fica a dela
  S.hsFim = 0;
}
const parada = (dur) => {
  if (!(dur > 0)) return;
  if (S.hsFim) { S.hsFim = Math.max(S.hsFim, agora + dur * 1000); return; }
  if (tm.getTimeScale() !== 1 || agora - S.hsUlt < num("hitstop_espera") * 1000) return;
  S.hsEscala = num("hitstop_escala");
  tm.setTimeScale(S.hsEscala);
  S.hsFim = agora + dur * 1000;
  S.hsUlt = agora;
};

// clarão (efeito "Clarao" do objeto)
const clarao = (o, dur) => {
  if (!(dur > 0) || !o.hasEffect("Clarao")) return;
  o.enableEffect("Clarao", true);
  o.setEffectDoubleParameter("Clarao", "lightness", num("flash_dano_luz"));
  o.__claraoFim = Math.max(o.__claraoFim || 0, S.t + dur);
};

// morte: clarão, parada e jatos do sangue do inimigo
const morre = (o, v) => {
  clarao(o, num("morte_flash_dur"));
  const chefe = v.has("chefe_final") && v.get("chefe_final").getAsBoolean();
  parada(num(chefe ? "hitstop_chefe" : "hitstop_morte"));
  const sangue = v.has("sangue") ? v.get("sangue").getAsString() : "";
  if (!sangue) return;
  const caixa = o.getAABB();
  const w = caixa.max[0] - caixa.min[0], h = caixa.max[1] - caixa.min[1];
  const cx = (caixa.min[0] + caixa.max[0]) / 2, cy = (caixa.min[1] + caixa.max[1]) / 2;
  const esp = num("morte_burst_espalha"), abre = num("morte_burst_angulo");
  for (let i = 0; i < Math.round(num("morte_burst_qtd")); i++) {
    const p = cena.createObject("sangue_" + sangue);
    if (!p) break;
    p.setLayer(o.getLayer());
    p.setZOrder(o.getZOrder() + 1);
    p.setPosition(cx + (Math.random() - 0.5) * w * esp, cy + (Math.random() - 0.5) * h * esp);
    p.setAngle(-90 + (Math.random() - 0.5) * abre);
  }
};

for (const o of objects) {
  const v = o.getVariables();
  if (!v.has("vida")) continue;
  const vida = v.get("vida").getAsNumber();
  const morto = v.has("morto") && v.get("morto").getAsBoolean();
  const fase = v.has("fase") ? v.get("fase").getAsNumber() : 0;
  if (o.__vidaVista === undefined) {
    o.__vidaVista = vida; o.__mortoVisto = morto; o.__faseVista = fase; o.__claraoFim = 0;
    continue;
  }
  const perdeu = o.__vidaVista - vida;
  o.__vidaVista = vida;
  if (perdeu > 0) {
    clarao(o, num("flash_dano_dur"));
    if (perdeu >= num("hitstop_golpe_dano")) parada(num("hitstop_golpe"));
  }
  if (morto && !o.__mortoVisto) morre(o, v);
  o.__mortoVisto = morto;
  if (fase > o.__faseVista) parada(num("hitstop_chefe"));
  o.__faseVista = fase;
  if (o.__claraoFim && S.t >= o.__claraoFim) o.__claraoFim = 0;
  // fora do clarão o efeito fica desligado (sem passe de filtro)
  if (!o.__claraoFim && o.hasEffect("Clarao") && o.isEffectEnabled("Clarao")) o.enableEffect("Clarao", false);
}

// pato: amassa no pouso, estica no pulo (só no desenho) e deixa eco no dash
const P = S.pato || (S.pato = { chao: true, subida: 0, queda: 0, a: 0, ini: -1, dur: 1, sx: 1, sy: 1 });
P.sx = 1; P.sy = 1;
const pato = (cena.getObjects("pato") || [])[0];
if (pato) {
  const vivo = !pato.getVariables().get("morto").getAsBoolean();
  const pf = pato.getBehavior("PlatformerObject");
  if (pf) {
    const chao = pf.isOnFloor(), subida = pf.getCurrentJumpSpeed(), queda = pf.getCurrentFallSpeed();
    if (chao && !P.chao) {
      const qmin = num("squash_queda_min");
      const f = Math.min(1, Math.max(0, (P.queda - qmin) / Math.max(1, num("squash_queda_ref") - qmin)));
      if (f > 0) { P.a = -num("squash_pouso") * f; P.ini = S.t; P.dur = num("squash_dur"); }
    }
    if (subida > P.subida + 1) { P.a = num("stretch_pulo"); P.ini = S.t; P.dur = num("stretch_dur"); }
    P.chao = chao; P.subida = subida; P.queda = chao ? 0 : Math.max(0, queda - subida);
    const k = P.dur > 0 ? (S.t - P.ini) / P.dur : 1;
    if (vivo && k >= 0 && k < 1) {
      const a = P.a * (1 - k) * (1 - k);
      P.sy = 1 + a;
      P.sx = 1 / Math.max(0.2, P.sy);
    }
  }
  const dash = pato.getTimerElapsedTimeInSecondsOrNaN("__PlatformerDash_SustainTime") >= 0;
  if (vivo && dash && num("dash_eco_vida") > 0) {
    S.ecoT -= dt;
    if (S.ecoT <= 0) {
      S.ecoT = num("dash_eco_intervalo");
      const f = pato.getRendererObject();
      if (f && f.texture && f.parent) {
        const e = new PIXI.Sprite(f.texture);
        e.anchor.copyFrom(f.anchor); e.pivot.copyFrom(f.pivot); e.position.copyFrom(f.position);
        e.scale.copyFrom(f.scale); e.skew.copyFrom(f.skew); e.rotation = f.rotation;
        e.tint = cor("dash_eco_cor");
        e.alpha = num("dash_eco_opacidade");
        e.zIndex = pato.getZOrder() - 0.5;
        f.parent.addChild(e);
        S.ecos.push({ s: e, ini: S.t, a0: e.alpha });
      }
    }
  } else S.ecoT = 0;
}
const vidaEco = Math.max(0.001, num("dash_eco_vida"));
S.ecos = S.ecos.filter((x) => {
  const k = (S.t - x.ini) / vidaEco;
  if (k >= 1 || !x.s.parent) { x.s.destroy(); return false; }
  x.s.alpha = x.a0 * (1 - k);
  return true;
});
if (!cena.__amassaPato) {
  // por fora do desenho (e do giro do pulo): muda a escala só enquanto desenha e devolve depois
  cena.__amassaPato = true;
  const desenha = cena.render.bind(cena);
  cena.render = function (...args) {
    const st = cena.__efeitos && cena.__efeitos.pato;
    const p = st && (st.sx !== 1 || st.sy !== 1) ? (cena.getObjects("pato") || [])[0] : null;
    if (!p) return desenha(...args);
    const x = p.getX(), y = p.getY(), ex = p.getScaleX(), ey = p.getScaleY();
    const cx = p.getCenterXInScene(), base = p.getDrawableY() + p.getHeight();
    p.setScaleX(ex * st.sx);
    p.setScaleY(ey * st.sy);
    p.setX(x + cx - p.getCenterXInScene());   // centro e pés no mesmo lugar
    p.setY(y + base - (p.getDrawableY() + p.getHeight()));
    try { return desenha(...args); } finally { p.setX(x); p.setY(y); p.setScaleX(ex); p.setScaleY(ey); }
  };
}

// rastro das balas: um Graphics por camada, logo abaixo das balas
for (const k in S.rastros) { S.rastros[k].clear(); S.rastros[k].__z = Infinity; }
const grafico = (camada, z) => {
  let g = S.rastros[camada];
  if (!g) {
    g = S.rastros[camada] = new PIXI.Graphics();
    g.__z = Infinity;
    cena.getLayer(camada).getRenderer().getRendererObject().addChild(g);
  }
  g.__z = Math.min(g.__z, z);
  return g;
};
const rastro = (nome, corK, opK) => {
  const c = cor(corK), op = num(opK), esp = num("rastro_bala_espessura"), max = num("rastro_bala_max");
  const seg = Math.max(1, Math.round(num("rastro_bala_segmentos"))), tempo = num("rastro_bala_tempo");
  for (const b of cena.getObjects(nome) || []) {
    const x = b.getCenterXInScene(), y = b.getCenterYInScene();
    if (b.__rx !== undefined && dt > 0 && op > 0) {
      const dx = b.__rx - x, dy = b.__ry - y, d = Math.hypot(dx, dy);
      const len = Math.min(max, (d / dt) * tempo);
      if (len > 1 && d > 0 && d < max * 4) {   // pulo grande (nasceu/ricocheteou longe): sem rastro neste quadro
        const ux = dx / d * len, uy = dy / d * len;
        const g = grafico(b.getLayer(), b.getZOrder());
        for (let i = 0; i < seg; i++) {
          g.lineStyle(esp * (1 - i / seg * 0.5), c, op * (1 - i / seg));
          g.moveTo(x + ux * i / seg, y + uy * i / seg);
          g.lineTo(x + ux * (i + 1) / seg, y + uy * (i + 1) / seg);
        }
      }
    }
    b.__rx = x; b.__ry = y;
  }
};
rastro("projetil", "rastro_bala_cor", "rastro_bala_opacidade");
rastro("projetil_inimigo", "rastro_inimigo_cor", "rastro_inimigo_opacidade");
for (const k in S.rastros) { const g = S.rastros[k]; if (g.__z !== Infinity && g.zIndex !== g.__z - 0.5) g.zIndex = g.__z - 0.5; }

// moedas: o brilho (Glow) só nas x5/x10
const mMin = num("moeda_brilho_mult_min");
for (const m of cena.getObjects("moeda") || []) {
  if (m.getVariables().get("mult").getAsNumber() < mMin && m.hasEffect("Effect") && m.isEffectEnabled("Effect")) {
    m.enableEffect("Effect", false);
  }
}'''


def js(codigo, objetos=''):
    return {'type': 'BuiltinCommonInstructions::JsCode', 'inlineCode': codigo.split('\n'), 'parameterObjects': objetos,
            'useStrict': True, 'eventsSheetExpanded': False}


def comentario(texto):
    return {'type': 'BuiltinCommonInstructions::Comment', 'color': {'b': 109, 'g': 230, 'r': 255, 'textB': 0, 'textG': 0,
            'textR': 0}, 'comment': texto}


def quadros_morte_sapo():
    """gera frogger_death_NN.png: o último quadro de dano achata para o chão, escurece e some."""
    from PIL import Image
    base = Image.open(os.path.join(RAIZ, PASTA_SAPO, 'frogger_hurt_03.png')).convert('RGBA')
    W, H = base.size
    x0, y0, x1, y1 = base.getbbox()
    corpo = base.crop((x0, y0, x1, y1))
    cw, ch = corpo.size
    nomes = []
    for i in range(N_MORTE_SAPO):
        t = (i + 1) / N_MORTE_SAPO
        sy = 1 - 0.8 * t ** 1.3
        sx = 1 + 0.3 * t
        w, h = max(1, round(cw * sx)), max(1, round(ch * sy))
        q = corpo.resize((w, h), Image.NEAREST)
        px = q.load()
        escuro, alfa = 1 - 0.45 * t, 1 - t ** 2.2
        for yy in range(h):
            for xx in range(w):
                r, g, b, a = px[xx, yy]
                px[xx, yy] = (round(r * escuro), round(g * escuro), round(b * escuro), round(a * alfa))
        tela = Image.new('RGBA', (W, H))
        tela.paste(q, (round((x0 + x1) / 2 - w / 2), y1 - h), q)
        nome = f'frogger_death_{i:02d}.png'
        caminho = os.path.join(RAIZ, PASTA_SAPO, nome)
        if not os.path.exists(caminho):
            tela.save(caminho)
        nomes.append(nome)
    return nomes


def migra(d):
    # variáveis
    efeitos = next((v for v in d['variables'] if v['name'] == 'efeitos'), None)
    if efeitos is None:
        efeitos = {'name': 'efeitos', 'persistentUuid': ids('var/efeitos'), 'type': 'structure', 'children': []}
        d['variables'].append(efeitos)
    poe_vars(ids, efeitos['children'], 'efeitos', VARS)

    # 1. clarão em todo inimigo
    inimigos = next(g for g in d['objectsGroups'] if g['name'] == 'Inimigo')['objects']
    for nome in [o['name'] for o in inimigos]:
        o = objeto(d, nome)
        if o is not None and not any(e['name'] == 'Clarao' for e in o.get('effects', [])):
            o.setdefault('effects', []).append(efeito('HslAdjustment', 'Clarao',
                                                      {'hue': 0, 'saturation': 0, 'lightness': 0, 'alpha': 1},
                                                      bools={'colorize': False}))

    # 9. MotionBlur parado das balas
    for nome in ('projetil', 'projetil_inimigo'):
        o = objeto(d, nome)
        o['effects'] = [e for e in o['effects'] if not (e['effectType'] == 'MotionBlur' and
                        e['doubleParameters'].get('velocityX') == 0 and e['doubleParameters'].get('velocityY') == 0)]

    # 7. clima das camadas
    for nome_cena, ajuste in CLIMA.items():
        camadas = {c['name']: c for c in cena(d, nome_cena)['layers']}
        fundo = camadas['Fundo']
        if not any(e['name'] == 'Clima' for e in fundo['effects']):
            fundo['effects'].append(efeito('Adjustment', 'Clima', ajuste))

    # 10. sapo morre com animação
    sapo = objeto(d, 'sapo')
    if not any(a['name'] == 'morte' for a in sapo['animations']):
        novos = quadros_morte_sapo()
        tem = {r['name'] for r in d['resources']['resources']}
        for n in novos:
            if n not in tem:
                d['resources']['resources'].append({'file': f'{PASTA_SAPO}/{n}', 'kind': 'image', 'metadata': '',
                                                    'name': n, 'smoothed': False, 'userAdded': True})
        dano = next(a for a in sapo['animations'] if a['name'] == 'tomou_dano')['directions'][0]
        modelo = dano['sprites'][-1]
        quadros = [json.loads(json.dumps(q)) for q in dano['sprites']]
        for n in novos:
            q = json.loads(json.dumps(modelo))
            q['image'] = n
            quadros.append(q)
        sapo['animations'].append({'name': 'morte', 'useMultipleDirections': False, 'directions': [
            {'looping': False, 'timeBetweenFrames': dano['timeBetweenFrames'], 'sprites': quadros}]})

    # 5. sumiço do inimigo sem animação "morte": duração em efeitos.morte_fade_dur
    C = folha(d, 'Combate')['events']
    morte = next(e for e in C if e.get('name') == 'Morte do Inimigo')['events']
    fade, apaga = morte[1]['actions'][0], morte[3]['conditions'][2]
    if fade['parameters'][3] == 'max(0, 255 * (1 - Inimigo.ObjectTimerElapsedTime("morte")))':
        fade['parameters'][3] = ('max(0, 255 * (1 - Inimigo.ObjectTimerElapsedTime("morte") / '
                                 'max(0.01, GlobalVariable(efeitos.morte_fade_dur))))')
    if apaga['type']['value'] == 'CompareObjectTimer' and apaga['parameters'] == ['Inimigo', '"morte"', '>', '1']:
        apaga['parameters'][3] = 'GlobalVariable(efeitos.morte_fade_dur)'

    # eventos: efeitos no fim do Combate, transição no começo do Jogador
    if not acha(C, 'Efeitos visuais'):
        C.append(grupo('Efeitos visuais', [
            comentario('Efeitos visuais (t243): clarão no dano, parada curta, sangue na morte, eco do dash, pato '
                       'amassa/estica, rastro das balas, brilho só nas moedas x5/x10. Números em efeitos.* (global).'),
            js(EFEITOS, 'Inimigo')]))
    J = folha(d, 'Jogador')['events']
    if not acha(J, 'Transição de cena'):
        J.insert(0, grupo('Transição de cena', [
            comentario('Transição de cena (t243): escurece antes de trocar de cena e clareia ao chegar '
                       '(efeitos.transicao_saida, transicao_entrada, transicao_cor).'),
            js(TRANSICAO)]))


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'efeitos' for v in d['variables']), 't243')
