// Placar global do pato: Cloudflare Worker + D1.
//   POST <base>/comecar   {nivel}            -> {token}         (no começo da corrida)
//   POST <base>           {corrida_fim, nome, upgrades, token}  -> {ok, pontos, posicao_tempo, posicao_pontos}
//   GET  <base>/pais                                           -> {pais} (país de quem pede; nada é guardado: o jogo escolhe o idioma)
//   GET  <base>?nivel=Inferno&tipo=tempo|pontos&n=20           -> {nivel, tipo, linhas: [...]} (melhor de cada nome)
//   GET  <base>?todas=1&nivel=(opcional)&ordem=pontos|tempo|abates|mortes|data&dir=asc|desc&pagina=1 -> {pagina, por_pagina, total, linhas: [...]} (todas as corridas, uma por linha, POR_PAGINA por página)
// Cada linha traz pais: o código ISO de 2 letras do país de onde a corrida foi enviada (request.cf.country), '' se não souber.
// Corridas ocultas (moderação ou nome banido: admin.mjs) não aparecem no placar nem contam nas posições.
// Nenhum IP é guardado: os limites por IP ficam nos contadores de rate limiting da Cloudflare (bindings LIMITE_*).
// <base> é a rota do worker (ex.: https://seu-dominio/api/placar).
import { REGRAS, confere, criaToken, confereToken } from './regras.js';

const POR_PAGINA = 50;   // corridas por página em ?todas=1

function json(dados, status, cors) {
  return new Response(JSON.stringify(dados), {
    status, headers: { 'Content-Type': 'application/json; charset=utf-8', ...cors },
  });
}

function cabecalhosCors(req, env) {
  const origem = req.headers.get('Origin');
  if (!origem) return {};
  const permitidas = String(env.ORIGENS || '').split(',').map((s) => s.trim()).filter(Boolean);
  const mesma = new URL(req.url).origin === origem;
  if (!mesma && !permitidas.includes(origem)) return null;
  return { 'Access-Control-Allow-Origin': origem, 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type', 'Vary': 'Origin' };
}

// chave dos contadores de rate limiting: hash do IP com o segredo (o IP nem vai em claro para o contador)
async function chaveIp(req, segredo) {
  const ip = req.headers.get('CF-Connecting-IP') || 'local';
  const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(`${segredo}|${ip}`));
  return [...new Uint8Array(d)].slice(0, 12).map((b) => b.toString(16).padStart(2, '0')).join('');
}

// binding de rate limiting da Cloudflare (contador em memória, nada é guardado); sem o binding (testes, dev) não limita
async function passa(limitador, chave) {
  return !limitador || (await limitador.limit({ key: chave })).success;
}

async function posicao(db, nivel, tipo, valor) {
  const sql = tipo === 'tempo'
    ? 'SELECT COUNT(*) AS n FROM (SELECT MIN(tempo) AS v FROM corridas WHERE nivel = ? AND oculto = 0 GROUP BY nome) WHERE v < ?'
    : 'SELECT COUNT(*) AS n FROM (SELECT MAX(pontos) AS v FROM corridas WHERE nivel = ? AND oculto = 0 GROUP BY nome) WHERE v > ?';
  const r = await db.prepare(sql).bind(nivel, valor).first();
  return (r?.n ?? 0) + 1;
}

async function conta(db, sql, ...args) {
  return (await db.prepare(sql).bind(...args).first())?.n ?? 0;
}

// Limite de todos juntos (por minuto e por hora), contado nas próprias corridas; o por IP fica no binding LIMITE_ENVIOS.
async function limiteGlobal(db, agora) {
  const desde = 'SELECT COUNT(*) AS n FROM corridas WHERE criado > ?';
  if (await conta(db, desde, agora - 60_000) >= REGRAS.envios_globais_por_minuto) return 'placar ocupado, tente daqui a pouco';
  if (await conta(db, desde, agora - 3600_000) >= REGRAS.envios_globais_por_hora) return 'placar ocupado, tente mais tarde';
  return null;
}

// país do IP, do próprio Cloudflare; XX (desconhecido) e T1 (Tor) viram ''
function paisDe(req) {
  const p = String(req.cf?.country ?? '').toUpperCase();
  return /^[A-Z]{2}$/.test(p) && p !== 'XX' && p !== 'T1' ? p : '';
}

function recusa(motivo, extra, status, cors) {
  console.log(JSON.stringify({ recusa: motivo, ...extra }));   // aparece no npx wrangler tail
  return json({ erro: motivo }, status, cors);
}

export async function trata(req, env, agora = Date.now()) {
  const cors = cabecalhosCors(req, env);
  if (cors === null) return json({ erro: 'origem não permitida' }, 403, {});
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
  if (!env.PLACAR_SEGREDO) return json({ erro: 'servidor sem PLACAR_SEGREDO' }, 500, cors);
  const url = new URL(req.url);

  if (req.method === 'GET' && url.pathname.endsWith('/pais')) {
    return new Response(JSON.stringify({ pais: paisDe(req) }), {
      status: 200, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'private, no-store', ...cors },
    });
  }

  if (req.method === 'GET' && url.searchParams.has('todas')) {
    const nivel = url.searchParams.get('nivel') || '';
    if (nivel && !REGRAS.niveis[nivel]) return json({ erro: 'fase desconhecida' }, 400, cors);
    // ordem = coluna (lista fixa, nunca vai direto para o SQL); dir = asc|desc, e sem dir vale o melhor primeiro
    const COLUNAS = { pontos: ['pontos', 'DESC'], tempo: ['tempo', 'ASC'], abates: ['abates', 'DESC'], mortes: ['mortes', 'ASC'], data: ['criado', 'DESC'], recentes: ['criado', 'DESC'] };
    const [coluna, dirPadrao] = COLUNAS[url.searchParams.get('ordem')] || COLUNAS.pontos;
    const dir = { asc: 'ASC', desc: 'DESC' }[url.searchParams.get('dir')] || dirPadrao;
    const ordem = coluna === 'criado' ? `criado ${dir}` : `${coluna} ${dir}, criado ASC`;
    const pagina = Math.max(1, Math.floor(Number(url.searchParams.get('pagina'))) || 1);
    const onde = nivel ? 'oculto = 0 AND nivel = ?' : 'oculto = 0';
    const filtro = nivel ? [nivel] : [];
    const { total } = await env.DB.prepare(`SELECT COUNT(*) AS total FROM corridas WHERE ${onde}`).bind(...filtro).first();
    const { results } = await env.DB.prepare(
      `SELECT nivel, nome, pais, tempo, pontos, abates, dano, mortes, idas_hub, criado FROM corridas WHERE ${onde} ORDER BY ${ordem} LIMIT ? OFFSET ?`,
    ).bind(...filtro, POR_PAGINA, (pagina - 1) * POR_PAGINA).all();
    const linhas = results.map((r, i) => ({ ...r, posicao: (pagina - 1) * POR_PAGINA + i + 1 }));
    return new Response(JSON.stringify({ pagina, por_pagina: POR_PAGINA, total, linhas }), {
      status: 200, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'public, max-age=30', ...cors },
    });
  }

  if (req.method === 'GET') {
    const nivel = url.searchParams.get('nivel');
    const tipo = url.searchParams.get('tipo') === 'pontos' ? 'pontos' : 'tempo';
    const n = Math.min(100, Math.max(1, Number(url.searchParams.get('n')) || 20));
    if (!REGRAS.niveis[nivel]) return json({ erro: 'fase desconhecida' }, 400, cors);
    // SQLite: com um único MIN/MAX, as outras colunas vêm da linha do melhor resultado de cada nome
    const sql = tipo === 'tempo'
      ? 'SELECT nome, pais, MIN(tempo) AS tempo, pontos, abates, dano, mortes, idas_hub, upgrades, criado FROM corridas WHERE nivel = ? AND oculto = 0 GROUP BY nome ORDER BY tempo ASC, criado ASC LIMIT ?'
      : 'SELECT nome, pais, MAX(pontos) AS pontos, tempo, abates, dano, mortes, idas_hub, upgrades, criado FROM corridas WHERE nivel = ? AND oculto = 0 GROUP BY nome ORDER BY pontos DESC, criado ASC LIMIT ?';
    const { results } = await env.DB.prepare(sql).bind(nivel, n).all();
    const linhas = results.map((r, i) => ({ ...r, posicao: i + 1, upgrades: JSON.parse(r.upgrades || '{}') }));
    return new Response(JSON.stringify({ nivel, tipo, linhas }), {
      status: 200, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'public, max-age=30', ...cors },
    });
  }

  if (req.method !== 'POST') return json({ erro: 'método não permitido' }, 405, cors);
  // o navegador sempre manda Origin num POST de outro domínio; sem ele é um script chamando direto
  if (!req.headers.get('Origin')) return json({ erro: 'origem não permitida' }, 403, cors);
  const chave = await chaveIp(req, env.PLACAR_SEGREDO);
  let corpo;
  try { corpo = await req.json(); } catch { return json({ erro: 'json inválido' }, 400, cors); }

  if (url.pathname.endsWith('/comecar')) {
    if (!REGRAS.niveis[corpo?.nivel]) return json({ erro: 'fase desconhecida' }, 400, cors);
    // limite de tokens por IP: binding LIMITE_TOKENS do wrangler.toml (rate limiting da Cloudflare)
    if (!(await passa(env.LIMITE_TOKENS, chave))) return recusa('tokens demais, espere um pouco', {}, 429, cors);
    return json({ token: await criaToken(env.PLACAR_SEGREDO, corpo.nivel, agora) }, 200, cors);
  }

  const { erro, corrida: c } = confere(corpo);
  const dados = { nivel: corpo?.nivel, nome: corpo?.nome, tempo: corpo?.tempo, abates: corpo?.abates, pts_abates: corpo?.pts_abates };
  if (erro) return recusa(erro, dados, 400, cors);
  const tk = await confereToken(env.PLACAR_SEGREDO, corpo.token, c, agora);
  if (tk.erro) return recusa(tk.erro, dados, 400, cors);

  if (!(await passa(env.LIMITE_ENVIOS, chave))) return recusa('envios demais, espere um pouco', dados, 429, cors);
  const limite = await limiteGlobal(env.DB, agora);
  if (limite) return recusa(limite, dados, 429, cors);

  // nome banido: a corrida entra oculta e a resposta é a mesma (quem foi banido não percebe)
  const banido = await conta(env.DB, "SELECT COUNT(*) AS n FROM banidos WHERE tipo = 'nome' AND valor = ?", c.nome.toLowerCase());
  try {
    await env.DB.prepare(
      'INSERT INTO corridas (token_id, nivel, nome, tempo, pontos, abates, pts_abates, dano, mortes, idas_hub, upgrades, criado, oculto, pais) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
    ).bind(tk.id, c.nivel, c.nome, c.tempo, c.pontos, c.abates, c.pts_abates, c.dano, c.mortes, c.idas_hub,
      JSON.stringify(c.upgrades), agora, banido ? 1 : 0, paisDe(req)).run();
  } catch (e) {
    if (String(e).includes('UNIQUE')) return json({ erro: 'token já usado' }, 409, cors);
    throw e;
  }
  return json({
    ok: true, pontos: c.pontos,
    posicao_tempo: await posicao(env.DB, c.nivel, 'tempo', c.tempo),
    posicao_pontos: await posicao(env.DB, c.nivel, 'pontos', c.pontos),
  }, 200, cors);
}

export default { fetch: (req, env) => trata(req, env) };
