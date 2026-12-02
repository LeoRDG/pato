"""Tarefa 254: jogo em inglês fora do Brasil.
Folha nova Idioma (ligada no começo de todas as cenas): pergunta ao servidor do placar o país de quem joga
(GET placar_url + "/pais", nada é guardado lá) e escolhe o idioma: português se o país estiver em idioma_paises_pt
("BR"), inglês nos outros. Sem resposta (fora do ar, export local), vale o idioma do navegador; o último país fica no
localStorage (pato_pais) para a próxima visita já começar certa. idioma_forcar ("pt" ou "en") passa por cima de tudo.
A tradução é só no desenho: o tradutor entra no TextRuntimeObjectRenderer e troca, no texto que vai para a tela, os
trechos em português pelos de traducao_en (lista de {pt, en}, editável no GDevelop; trechos mais longos primeiro,
palavra inteira, sem diferença de maiúsculas). O texto guardado no objeto (getString) continua em português, então
nenhuma comparação dos eventos muda. Os nomes dos jogadores nos placares ficam fora (__semTraducao).
Rodar uma vez:  python3 tools/t254_idioma.py
"""
from gd_mig import *

ids = Ids('t254')

# (pt, en): pt sem acento, como aparece na tela; vale como palavra/trecho em qualquer texto (maiúsculas ou não)
TRADUCOES = [
    # HUD e armas
    ('RECARREGAR', 'RELOAD'), ('moedas', 'coins'), ('MUNICAO', 'AMMO'),
    ('PISTOLA', 'PISTOL'), ('DOZE', 'SHOTGUN'), ('LANCA-GRANADAS', 'GRENADE LAUNCHER'),
    # fases e chefes
    ('PURGATORIO', 'PURGATORY'), ('PARAISO', 'PARADISE'),
    ('DEMONIO DO CUTELO', 'CLEAVER DEMON'), ('CUTULU, O QUE SONHA', 'CUTULU, THE DREAMER'),
    ('OFANIM, O GUARDIAO', 'OPHANIM, THE GUARDIAN'), ('CAVEIRA GIGANTE', 'GIANT SKULL'), ('DEUS', 'GOD'),
    # portais e tutorial do hub
    ('[E] ENTRAR NO ', '[E] ENTER '), ('ENTRAR NO PORTAL', 'ENTER PORTAL'), ('PORTAIS', 'PORTALS'),
    ('ANDAR', 'MOVE'), ('ANALOGICO ESQUERDO', 'LEFT STICK'), ('ANALOGICO DIREITO', 'RIGHT STICK'),
    ('ESPACO', 'SPACE'), ('PULO DUPLO', 'DOUBLE JUMP'), ('BOTAO DE PULO', 'JUMP BUTTON'),
    ('BOTAO DE DASH', 'DASH BUTTON'), ('MIRA E TIRO', 'AIM AND SHOOT'), ('MIRAR E ATIRAR', 'AIM AND SHOOT'),
    ('MERCADOR', 'MERCHANT'), ('BOTAO USAR', 'USE BUTTON'),
    # loja e atributos
    ('Cadencia', 'Fire rate'), ('Dano', 'Damage'), ('Velocidade', 'Speed'), ('Vida', 'Health'),
    ('Ricochete', 'Ricochet'), ('Perfuracao', 'Piercing'), ('Eletricidade', 'Electricity'),
    ('-10% de espera entre tiros e -20% de recarga', '-10% time between shots and -20% reload time'),
    ('+15% de dano por nivel', '+15% damage per level'),
    ('+10% de velocidade por nivel', '+10% speed per level'),
    ('+25 de vida maxima por nivel', '+25 max health per level'),
    ('+1 ricochete por nivel; a bala perde dano a cada ricochete', '+1 ricochet per level; bullets lose damage on each bounce'),
    ('+1 inimigo atravessado por bala por nivel', '+1 enemy pierced per bullet per level'),
    ('Raios ligam as balas no ar e dao dano em quem encostar; +dano por nivel',
     'Lightning links bullets in the air and damages whatever it touches; +damage per level'),
    ('precisa de', 'needs'), ('BLOQ', 'LOCKED'), ('NIVEL', 'LEVEL'), ('TERMINE O', 'FINISH'),
    ('PARA O NIVEL', 'FOR LEVEL'), ('COMPRAR', 'BUY'), ('PEGAR', 'PICK UP'), ('EQUIPADA', 'EQUIPPED'),
    ('DANO/TIRO', 'DMG/SHOT'), ('TIROS/S', 'SHOTS/S'), ('DANO/S', 'DMG/S'), ('PENTE', 'MAGAZINE'),
    ('RECARGA', 'RELOAD'), ('SEG', 'S'), ('MOBILIDADE', 'MOBILITY'),
    # nome no placar
    ('ESCOLHA SEU NOME PARA O PLACAR', 'CHOOSE YOUR LEADERBOARD NAME'), ('SEU NOME NO PLACAR', 'YOUR LEADERBOARD NAME'),
    ('TOQUE AQUI PARA ESCOLHER SEU NOME', 'TAP HERE TO CHOOSE YOUR NAME'), ('TOQUE PARA TROCAR', 'TAP TO CHANGE'),
    ('NOME:', 'NAME:'), ('ENTER SALVA', 'ENTER SAVES'), ('ESC CANCELA', 'ESC CANCELS'), ('OK SALVA', 'OK SAVES'),
    ('TOQUE FORA PARA SAIR', 'TAP OUTSIDE TO CLOSE'),
    # placares e tela de resultado
    ('CARREGANDO...', 'LOADING...'), ('MAIS PONTOS', 'MOST POINTS'), ('MAIS RAPIDOS', 'FASTEST'),
    ('NINGUEM AINDA', 'NOBODY YET'), ('PLACAR FORA DO AR', 'LEADERBOARD OFFLINE'),
    ('PLACAR GLOBAL DESLIGADO', 'GLOBAL LEADERBOARD OFF'), ('SEU RECORDE', 'YOUR BEST'), ('ESTA CORRIDA', 'THIS RUN'),
    ('CONCLUIDO', 'COMPLETE'), ('TEMPO', 'TIME'), ('PONTOS', 'POINTS'), ('NOVO RECORDE', 'NEW RECORD'),
    ('FASE CONCLUIDA', 'LEVEL COMPLETE'), ('BONUS DE TEMPO', 'TIME BONUS'), ('DANO RECEBIDO', 'DAMAGE TAKEN'),
    ('MORTES', 'DEATHS'), ('IDAS AO HUB', 'HUB TRIPS'), ('ENVIANDO PARA O PLACAR...', 'SENDING TO THE LEADERBOARD...'),
    ('PLACAR GLOBAL:', 'GLOBAL LEADERBOARD:'), ('NO TEMPO,', 'IN TIME,'), ('NOS PONTOS', 'IN POINTS'),
    ('NAO ENTROU NO PLACAR GLOBAL', 'NOT ON THE GLOBAL LEADERBOARD'), ('SESSAO PARCIAL', 'PARTIAL SESSION'),
    ('NAO ENTRA NO PLACAR', "DOESN'T COUNT FOR THE LEADERBOARD"),
    ('ESPACO, ENTER OU CLIQUE PARA CONTINUAR', 'SPACE, ENTER OR CLICK TO CONTINUE'),
    # recusas do servidor (aparecem depois de NAO ENTROU NO PLACAR GLOBAL:)
    ('ORIGEM NAO PERMITIDA', 'ORIGIN NOT ALLOWED'), ('METODO NAO PERMITIDO', 'METHOD NOT ALLOWED'),
    ('JSON INVALIDO', 'INVALID JSON'), ('CORPO INVALIDO', 'INVALID REQUEST'), ('FASE DESCONHECIDA', 'UNKNOWN LEVEL'),
    ('CORRIDA PARCIAL', 'PARTIAL RUN'), ('INVALIDO', 'INVALID'), ('TEMPO ABAIXO DO MINIMO DA FASE', 'TIME BELOW THE LEVEL MINIMUM'),
    ('ABATES DEMAIS PARA O TEMPO', 'TOO MANY KILLS FOR THE TIME'), ('ABATES DEMAIS', 'TOO MANY KILLS'),
    ('PONTOS DE ABATE DEMAIS PARA O TEMPO', 'TOO MANY KILL POINTS FOR THE TIME'), ('PONTOS DE ABATE DEMAIS', 'TOO MANY KILL POINTS'),
    ('PONTOS DE ABATE MENORES QUE OS ABATES', 'KILL POINTS LOWER THAN KILLS'), ('FASE SEM O CHEFE MORTO', 'BOSS NOT DEFEATED'),
    ('UPGRADE ACIMA DO MAXIMO', 'UPGRADE ABOVE MAXIMUM'), ('SEM TOKEN', 'NO TOKEN'), ('TOKEN INVALIDO', 'INVALID TOKEN'),
    ('TOKEN DE OUTRA FASE', 'TOKEN FROM ANOTHER LEVEL'), ('TOKEN VENCIDO', 'EXPIRED TOKEN'), ('TOKEN JA USADO', 'TOKEN ALREADY USED'),
    ('TEMPO MENOR QUE O TEMPO REAL DA CORRIDA', 'TIME SHORTER THAN THE REAL RUN TIME'),
    ('ENVIOS DEMAIS, ESPERE UM POUCO', 'TOO MANY SUBMISSIONS, WAIT A BIT'),
    ('TOKENS DEMAIS, ESPERE UM POUCO', 'TOO MANY REQUESTS, WAIT A BIT'),
    ('PLACAR OCUPADO, TENTE DAQUI A POUCO', 'LEADERBOARD BUSY, TRY AGAIN SOON'),
    ('PLACAR OCUPADO, TENTE MAIS TARDE', 'LEADERBOARD BUSY, TRY AGAIN LATER'),
    ('SERVIDOR SEM PLACAR_SEGREDO', 'SERVER MISCONFIGURED'),
]

JS = r'''try {
  // Idioma (t254): português no Brasil, inglês fora. O país vem do servidor do placar (placar_url + "/pais"); sem
  // resposta vale o idioma do navegador. idioma_forcar ("pt"/"en") passa por cima. A tradução é só no desenho do texto:
  // o texto do objeto (getString) continua em português. Trechos em traducao_en (pt -> en).
  const jogo = runtimeScene.getGame();
  const V = jogo.getVariables();
  const I = gdjs.__idioma || (gdjs.__idioma = { lang: "", pais: null, pedido: false, re: null, dic: null });
  const tira = (s) => String(s).normalize("NFD").replace(/[̀-ͯ]/g, "");
  if (!I.re) {
    I.dic = {};
    const lista = V.get("traducao_en").getAllChildrenArray();
    for (const t of lista) {
      const pt = tira(t.getChild("pt").getAsString()).trim(), en = t.getChild("en").getAsString().trim();
      if (pt) I.dic[pt.toUpperCase()] = en;
    }
    const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const alnum = /[A-Za-z0-9]/;
    const partes = Object.keys(I.dic).sort((a, b) => b.length - a.length).map((k) =>
      (alnum.test(k[0]) ? "(?<![A-Za-z0-9])" : "") + esc(k) + (alnum.test(k[k.length - 1]) ? "(?![A-Za-z0-9])" : ""));
    I.re = partes.length ? new RegExp(partes.join("|"), "gi") : null;
    I.traduz = (s) => {
      if (I.lang !== "en" || !I.re || !s) return s;
      return tira(s).replace(I.re, (m) => {
        const en = I.dic[m.toUpperCase()];
        if (en === undefined) return m;
        // segue a caixa do original: TUDO MAIÚSCULO, Só a primeira, tudo minúsculo; misturado fica como está em en
        if (!/[a-z]/.test(m)) return en.toUpperCase();
        if (!/[A-Z]/.test(m)) return en.toLowerCase();
        if (/^[A-Z][^A-Z]*$/.test(m)) return en.charAt(0).toUpperCase() + en.slice(1).toLowerCase();
        return en;
      });
    };
  }
  // o tradutor entra no desenho dos textos (uma vez)
  const R = gdjs.TextRuntimeObjectRenderer && gdjs.TextRuntimeObjectRenderer.prototype;
  if (R && !R.__idioma) {
    R.__idioma = true;
    R.updateString = function () {
      const o = this._object;
      const s = o.__semTraducao ? o._str : I.traduz(o._str);
      this._text.text = s.length === 0 ? " " : s;
      this._text.updateText(false);
    };
    const pronto = R.ensureUpToDate;
    R.ensureUpToDate = function () { if (this._justCreated) this.updateString(); return pronto.call(this); };
  }
  // país: o último conhecido no localStorage; pede ao servidor uma vez por sessão
  if (!I.pedido) {
    I.pedido = true;
    try { I.pais = localStorage.getItem("pato_pais"); } catch (e) {}
    const url = V.get("placar_url").getAsString();
    if (url && typeof fetch === "function") {
      const lim = typeof AbortSignal !== "undefined" && AbortSignal.timeout ? { signal: AbortSignal.timeout(V.get("idioma_espera").getAsNumber() * 1000) } : {};
      fetch(url + "/pais", lim).then((r) => r.json()).then((j) => {
        if (j && typeof j.pais === "string" && j.pais) {
          I.pais = j.pais.toUpperCase();
          try { localStorage.setItem("pato_pais", I.pais); } catch (e) {}
        }
      }).catch(() => {});
    }
  }
  const forcar = V.get("idioma_forcar").getAsString().toLowerCase();
  let lang;
  if (forcar === "pt" || forcar === "en") lang = forcar;
  else if (I.pais) lang = V.get("idioma_paises_pt").getAsString().toUpperCase().split(/[^A-Z]+/).includes(I.pais) ? "pt" : "en";
  else lang = /^pt\b/i.test((navigator.languages && navigator.languages[0]) || navigator.language || "") ? "pt" : "en";
  V.get("idioma").setString(lang);
  // idioma mudou, ou cena nova: redesenha os textos que já existem
  if (lang !== I.lang || !runtimeScene.__idioma) {
    I.lang = lang;
    runtimeScene.__idioma = true;
    for (const o of runtimeScene.getAdhocListOfAllInstances()) {
      if (gdjs.TextRuntimeObject && o instanceof gdjs.TextRuntimeObject) {
        o._renderer.updateString();
        if (o._updateTextPosition) o._updateTextPosition();
      }
    }
  }
} catch (e) { console.warn("idioma:", e); }'''

# nomes dos jogadores nos placares não são traduzidos
MARCAS = [
    ('Hubs', 'Placar no portal (t206)',
     '        linha(i, "#" + l.posicao, l.nome, valor(l), eu ? cor("ui_cor_ouro") : cor("ui_cor_texto"), eu ? cor("ui_cor_ouro") : cor("ui_cor_dim"), l.pais);',
     '        st.textos[id + "_n" + i].__semTraducao = true;   // nome do jogador: o idioma (t254) não traduz'),
    ('Resultado', 'Tela de resultado (t203)',
     '      linha(i, "#" + l.posicao, l.nome, valor(l), eu ? cor("ui_cor_ouro") : cor("ui_cor_texto"), eu ? cor("ui_cor_ouro") : cor("ui_cor_dim"), l.pais);',
     '      st.textos[id + "_n" + i].__semTraducao = true;   // nome do jogador: o idioma (t254) não traduz'),
]


def js_de(d, onde, marca):
    evs = folha(d, onde)['events'] if onde == 'Hubs' else cena(d, onde)['events']
    return next(e for e in todos(evs) if e['type'].endswith('JsCode') and marca in '\n'.join(e['inlineCode']))


def migra(d):
    G = d['variables']
    poe_vars(ids, G, 'global', [('idioma', ''), ('idioma_forcar', ''), ('idioma_paises_pt', 'BR'), ('idioma_espera', 4)])
    if not any(v['name'] == 'traducao_en' for v in G):
        G.append({'name': 'traducao_en', 'persistentUuid': ids('var/traducao_en'), 'type': 'array', 'children': [
            {'type': 'structure', 'children': [var(ids, f'traducao_en/{i}', 'pt', pt), var(ids, f'traducao_en/{i}', 'en', en)]}
            for i, (pt, en) in enumerate(TRADUCOES)]})
    d['externalEvents'].append({'associatedLayout': 'Hub', 'name': 'Idioma', 'events': [
        {'type': 'BuiltinCommonInstructions::JsCode', 'inlineCode': JS.split('\n'), 'parameterObjects': '',
         'useStrict': True, 'eventsSheetExpanded': False}]})
    for L in d['layouts']:
        L['events'].insert(0, {'type': 'BuiltinCommonInstructions::Link', 'include': {'includeConfig': 0}, 'target': 'Idioma'})
    for onde, marca, depois, nova in MARCAS:
        linhas = js_de(d, onde, marca)['inlineCode']
        assert linhas.count(depois) == 1, onde
        linhas.insert(linhas.index(depois) + 1, nova)


if __name__ == '__main__':
    roda(migra, lambda d: any(f['name'] == 'Idioma' for f in d['externalEvents']), 't254')
