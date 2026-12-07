// Testa o worker inteiro contra um D1 falso (node:sqlite com o schema.sql de verdade).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
import { trata } from '../src/index.js';
import { pontos, limpaNome, confere } from '../src/regras.js';

function d1() {
  const db = new DatabaseSync(':memory:');
  db.exec(readFileSync(new URL('../schema.sql', import.meta.url), 'utf8'));
  return {
    prepare(sql) {
      let args = [];
      const st = db.prepare(sql);
      const api = {
        bind(...a) { args = a; return api; },
        async first() { return st.get(...args) ?? null; },
        async all() { return { results: st.all(...args) }; },
        async run() { st.run(...args); return { success: true }; },
      };
      return api;
    },
  };
}

const BASE = 'https://pato.exemplo/api/placar';
const env = () => ({ DB: d1(), PLACAR_SEGREDO: 'segredo-de-teste', ORIGENS: 'http://localhost:8765' });
const post = (url, corpo, origem = 'https://pato.exemplo', ip = '1.2.3.4') => new Request(url, { method: 'POST', body: JSON.stringify(corpo),
  headers: { 'Content-Type': 'application/json', ...(origem ? { Origin: origem } : {}), 'CF-Connecting-IP': ip } });
const corrida = (extra) => ({ nivel: 'Inferno', valida: true, nome: 'Leo', tempo: 300, abates: 40, pts_abates: 4000, dano: 50,
  mortes: 1, idas_hub: 0, pontos: 999999, upgrades: { dano: 2, vida: 1 }, ...extra });

async function token(e, nivel = 'Inferno', t0 = 1_000_000, ip) {
  return (await (await trata(post(`${BASE}/comecar`, { nivel }, undefined, ip), e, t0)).json()).token;
}
const erro = async (r) => (await r.json()).erro;

test('fórmula igual à do jogo', () => {
  // 150 + 1000 + (900 - 30,4833) * 10 - 110 * 20 - 1 ida ao hub * 200 = 7445
  assert.equal(pontos({ nivel: 'Inferno', pts_abates: 150, tempo: 30.4833, dano: 110, mortes: 0, idas_hub: 1 }), 7445);
  assert.equal(limpaNome('  <script>Léo</script>  '), 'scriptLéoscript');
  assert.equal(limpaNome(''), 'Pato');
});

test('corrida com token entra, com pontos do servidor, e aparece no placar', async () => {
  const e = env();
  const tk = await token(e);
  const r = await trata(post(BASE, corrida({ token: tk })), e, 1_000_000 + 301_000);
  const j = await r.json();
  assert.equal(r.status, 200, JSON.stringify(j));
  assert.equal(j.pontos, 4000 + 1000 + 6000 - 1000 - 1000);   // ignora o "pontos" que o jogo mandou
  assert.equal(j.posicao_tempo, 1);
  const top = await (await trata(new Request(`${BASE}?nivel=Inferno&tipo=tempo`), e)).json();
  assert.equal(top.linhas.length, 1);
  assert.deepEqual(top.linhas[0].upgrades, { dano: 2, vida: 1 });
  assert.equal(top.linhas[0].pais, '');   // sem request.cf (fora da Cloudflare)
});

test('GET /pais devolve o país de quem pede, sem guardar nada', async () => {
  const e = env();
  const r = new Request(`${BASE}/pais`, { headers: { Origin: 'http://localhost:8765' } });
  Object.defineProperty(r, 'cf', { value: { country: 'US' } });
  const res = await trata(r, e);
  assert.deepEqual(await res.json(), { pais: 'US' });
  assert.equal(res.headers.get('Cache-Control'), 'private, no-store');
  assert.equal(res.headers.get('Access-Control-Allow-Origin'), 'http://localhost:8765');
  assert.deepEqual(await (await trata(new Request(`${BASE}/pais`), e)).json(), { pais: '' });
  assert.equal((await e.DB.prepare('SELECT COUNT(*) AS n FROM corridas').first()).n, 0);
});

test('guarda o país de onde a corrida veio', async () => {
  const e = env();
  const tk = await token(e);
  const r = post(BASE, corrida({ token: tk }));
  Object.defineProperty(r, 'cf', { value: { country: 'br' } });
  assert.equal((await trata(r, e, 1_000_000 + 301_000)).status, 200);
  const tk2 = await token(e);
  const r2 = post(BASE, corrida({ nome: 'Anon', token: tk2 }));
  Object.defineProperty(r2, 'cf', { value: { country: 'T1' } });
  assert.equal((await trata(r2, e, 1_000_000 + 400_000)).status, 200);
  const top = await (await trata(new Request(`${BASE}?nivel=Inferno&tipo=tempo`), e)).json();
  assert.deepEqual(top.linhas.map((l) => [l.nome, l.pais]), [['Leo', 'BR'], ['Anon', '']]);
});

test('recusa token reusado, tempo mais rápido que o real, token de outra fase e corrida parcial', async () => {
  const e = env();
  const tk = await token(e);
  assert.equal((await trata(post(BASE, corrida({ token: tk })), e, 1_000_000 + 301_000)).status, 200);
  assert.equal((await trata(post(BASE, corrida({ token: tk })), e, 1_000_000 + 302_000)).status, 409);
  const tk2 = await token(e);
  assert.match((await (await trata(post(BASE, corrida({ token: tk2 })), e, 1_000_000 + 100_000)).json()).erro, /tempo real/);
  const tk3 = await token(e, 'Paraiso');
  assert.match((await (await trata(post(BASE, corrida({ token: tk3 })), e, 1_000_000 + 400_000)).json()).erro, /outra fase/);
  assert.match((await (await trata(post(BASE, corrida({ token: 'x.y' })), e, 2_000_000)).json()).erro, /token inválido/);
  assert.match((await (await trata(post(BASE, corrida({ valida: false })), e, 2_000_000)).json()).erro, /parcial/);
  assert.match((await (await trata(post(BASE, corrida({ tempo: 10 })), e, 2_000_000)).json()).erro, /mínimo/);
});

test('placar mostra o melhor de cada nome, na ordem certa', async () => {
  const e = env();
  let t = 1_000_000;
  for (const [nome, tempo] of [['Ana', 400], ['Ana', 200], ['Bia', 300]]) {
    const tk = await token(e, 'Inferno', t);
    t += 500_000;
    assert.equal((await trata(post(BASE, corrida({ nome, tempo, token: tk })), e, t)).status, 200);
    t += 61_000;   // fora da janela do limite por minuto
  }
  const top = await (await trata(new Request(`${BASE}?nivel=Inferno&tipo=tempo`), e)).json();
  assert.deepEqual(top.linhas.map((l) => [l.nome, l.tempo]), [['Ana', 200], ['Bia', 300]]);
  const pts = await (await trata(new Request(`${BASE}?nivel=Inferno&tipo=pontos`), e)).json();
  assert.equal(pts.linhas[0].nome, 'Ana');
});

test('limite de envios por IP (binding da Cloudflare) e origem', async () => {
  const e = env();
  const chaves = [];
  e.LIMITE_ENVIOS = { limit: async ({ key }) => { chaves.push(key); return { success: chaves.length <= 10 }; } };
  let ultimo;
  for (let i = 0; i < 11; i++) {
    const tk = await token(e, 'Inferno', 1_000_000);
    ultimo = await trata(post(BASE, corrida({ token: tk })), e, 1_000_000 + 301_000 + i);
  }
  assert.equal(ultimo.status, 429);
  assert.ok(chaves.every((k) => k === chaves[0] && !k.includes('1.2.3.4')));   // a chave é um hash, não o IP
  assert.equal((await trata(post(`${BASE}/comecar`, { nivel: 'Inferno' }, 'https://outro.site'), e)).status, 403);
  const ok = await trata(post(`${BASE}/comecar`, { nivel: 'Inferno' }, 'http://localhost:8765'), e);
  assert.equal(ok.headers.get('Access-Control-Allow-Origin'), 'http://localhost:8765');
});

test('coerência: chefe morto, pontos por abate, ritmo de abates e pontos, upgrades', async () => {
  const e = env();
  const manda = async (extra) => erro(await trata(post(BASE, corrida({ token: await token(e), ...extra })), e, 1_000_000 + 3_000_000));
  assert.match(await manda({ abates: 0, pts_abates: 0 }), /chefe/);
  assert.match(await manda({ abates: 3, pts_abates: 900 }), /chefe/);
  assert.match(await manda({ abates: 40, pts_abates: 1500 }), /menores que os abates/);
  assert.match(await manda({ tempo: 100, abates: 150, pts_abates: 9000 }), /abates demais para o tempo/);
  assert.match(await manda({ tempo: 100, abates: 40, pts_abates: 17000 }), /pontos de abate demais para o tempo/);
  assert.match(await manda({ upgrades: { dano: 4 } }), /upgrade/);
  // corridas reais de dez/2026 continuam entrando, inclusive a mais rápida
  for (const c of [
    { nivel: 'Inferno', tempo: 164.661, abates: 32, pts_abates: 7688, dano: 103, mortes: 0, idas_hub: 0 },
    { nivel: 'Purgatorio', tempo: 445.474, abates: 68, pts_abates: 15774, dano: 647, mortes: 2, idas_hub: 2 },
    { nivel: 'Paraiso', tempo: 587.867, abates: 12, pts_abates: 10703, dano: 576, mortes: 2, idas_hub: 1 },
  ]) assert.equal(confere({ ...corrida(c), upgrades: { cadencia: 3, dano: 3 } }).erro, undefined, c.nivel);
  // um jogador duas vezes mais rápido que a corrida mais rápida, com todos os abates, também entra
  assert.equal(confere(corrida({ tempo: 82, abates: 32, pts_abates: 7688 })).erro, undefined);
});

test('POST sem Origin (script chamando direto) é recusado', async () => {
  const e = env();
  assert.equal((await trata(post(`${BASE}/comecar`, { nivel: 'Inferno' }, null), e)).status, 403);
  const tk = await token(e);
  assert.equal((await trata(post(BASE, corrida({ token: tk }), null), e, 1_000_000 + 301_000)).status, 403);
});

test('corrida oculta e nome banido: some do placar e das posições, e quem foi banido não percebe', async () => {
  const e = env();
  let t = 1_000_000;
  const manda = async (nome, tempo) => {
    const tk = await token(e, 'Inferno', t);
    t += 400_000;
    const r = await trata(post(BASE, corrida({ nome, tempo, token: tk })), e, t);
    t += 61_000;
    return r.json();
  };
  const top = async () => (await (await trata(new Request(`${BASE}?nivel=Inferno&tipo=tempo`), e)).json()).linhas.map((l) => l.nome);
  await manda('Ana', 300);
  await manda('Bia', 200);
  await e.DB.prepare("UPDATE corridas SET oculto = 1 WHERE nome = 'Bia'").run();
  assert.deepEqual(await top(), ['Ana']);
  assert.equal((await manda('Caio', 250)).posicao_tempo, 1);   // a Bia oculta não conta na posição

  await e.DB.prepare("INSERT INTO banidos (tipo, valor, criado) VALUES ('nome', 'trapaça', 0)").run();
  const j = await manda('TRAPAÇA', 100);
  assert.equal(j.ok, true);
  assert.equal(j.posicao_tempo, 1);
  assert.deepEqual(await top(), ['Caio', 'Ana']);

  // nada de IP em lugar nenhum do banco
  const cols = (await e.DB.prepare("SELECT group_concat(name) AS c FROM pragma_table_info('corridas')").first()).c.split(',');
  assert.equal(cols.includes('ip'), false);
});

test('limites de todos juntos (minuto e hora) e de tokens', async () => {
  const e = env();
  const enche = async (n, de, passo) => {
    await e.DB.prepare('DELETE FROM corridas').run();
    for (let i = 0; i < n; i++) {
      await e.DB.prepare("INSERT INTO corridas (token_id, nivel, nome, tempo, pontos, abates, pts_abates, dano, mortes, idas_hub, upgrades, criado) VALUES (?, 'Inferno', 'x', 300, 1, 1, 1, 0, 0, 0, '{}', ?)")
        .bind(`t${i}`, de + i * passo).run();
    }
  };
  const manda = async () => erro(await trata(post(BASE, corrida({ token: await token(e, 'Inferno', 10_000_000 - 400_000) })), e, 10_000_000));
  await enche(120, 10_000_000 - 50_000, 100);
  assert.match(await manda(), /ocupado, tente daqui a pouco/);
  await enche(2000, 10_000_000 - 3_500_000, 1_000);   // espalhadas pela hora: ~17 no último minuto
  assert.match(await manda(), /mais tarde/);
  const e2 = { ...env(), LIMITE_TOKENS: { limit: async () => ({ success: false }) } };
  assert.equal((await trata(post(`${BASE}/comecar`, { nivel: 'Inferno' }), e2)).status, 429);
});

test('migração 0002 num banco antigo: apaga a coluna ip e mantém as corridas', () => {
  const db = new DatabaseSync(':memory:');
  db.exec(`CREATE TABLE corridas (id INTEGER PRIMARY KEY, token_id TEXT NOT NULL UNIQUE, nivel TEXT NOT NULL, nome TEXT NOT NULL,
    tempo REAL NOT NULL, pontos INTEGER NOT NULL, abates INTEGER NOT NULL, pts_abates INTEGER NOT NULL, dano INTEGER NOT NULL,
    mortes INTEGER NOT NULL, idas_hub INTEGER NOT NULL, upgrades TEXT NOT NULL, ip TEXT NOT NULL, criado INTEGER NOT NULL);
    CREATE INDEX corridas_tempo ON corridas (nivel, tempo); CREATE INDEX corridas_pontos ON corridas (nivel, pontos);
    CREATE INDEX corridas_ip ON corridas (ip, criado);
    INSERT INTO corridas VALUES (1, 'a', 'Inferno', 'leo', 164.6, 13981, 32, 7688, 103, 0, 0, '{}', 'abc123', 5);`);
  db.exec(readFileSync(new URL('../migrations/0002_moderacao.sql', import.meta.url), 'utf8'));
  const r = db.prepare('SELECT * FROM corridas').get();
  assert.equal('ip' in r, false);
  assert.equal(r.nome, 'leo');
  assert.equal(r.oculto, 0);
  assert.equal(r.pais, '');
});

test('?todas=1 lista todas as corridas, 50 por página, sem as ocultas', async () => {
  const e = env();
  for (let i = 0; i < 53; i++) {
    await e.DB.prepare('INSERT INTO corridas (token_id, nivel, nome, tempo, pontos, abates, pts_abates, dano, mortes, idas_hub, upgrades, criado, oculto) VALUES (?, ?, ?, 300, ?, 1, 1, 0, 0, 0, ?, ?, ?)')
      .bind(`t${i}`, i % 2 ? 'Inferno' : 'Paraiso', `n${i}`, 1000 + i, '{}', 1000 + i, i === 0 ? 1 : 0).run();
  }
  const pega = async (q) => (await trata(new Request(`${BASE}?todas=1&${q}`), e)).json();
  const p1 = await pega('pagina=1');
  assert.equal(p1.por_pagina, 50);
  assert.equal(p1.total, 52);                 // a oculta não conta
  assert.equal(p1.linhas.length, 50);
  assert.equal(p1.linhas[0].pontos, 1052);    // por pontos, do maior para o menor
  assert.equal(p1.linhas[0].posicao, 1);
  const p2 = await pega('pagina=2');
  assert.equal(p2.linhas.length, 2);
  assert.equal(p2.linhas[0].posicao, 51);
  assert.equal((await pega('nivel=Inferno&pagina=1')).total, 26);
  assert.equal((await pega('ordem=recentes&pagina=1')).linhas[0].criado, 1052);
  assert.equal((await pega('ordem=pontos&dir=asc&pagina=1')).linhas[0].pontos, 1001);   // a de 1000 é a oculta
  assert.equal((await pega('ordem=tempo&pagina=1')).linhas.length, 50);
  assert.equal((await pega('ordem=abates; DROP TABLE corridas&pagina=1')).linhas[0].pontos, 1052);   // coluna fora da lista: ordem padrão
  assert.equal((await pega('ordem=data&dir=asc&pagina=1')).linhas[0].criado, 1001);
  assert.equal((await pega('pagina=-3')).pagina, 1);
  assert.equal((await trata(new Request(`${BASE}?todas=1&nivel=Limbo`), e)).status, 400);
});
