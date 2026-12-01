// Moderação do placar no banco de produção (usa o wrangler já logado). Rodar desta pasta:
//   npm run admin -- recentes [n]          últimas corridas, com id, país e se está oculta (nenhum IP é guardado)
//   npm run admin -- ocultar <id> [id...]  tira corridas do placar (não apaga)
//   npm run admin -- mostrar <id> [id...]  devolve corridas ao placar
//   npm run admin -- banir-nome <nome>     oculta as corridas desse nome e as próximas que vierem
//   npm run admin -- desbanir-nome <nome>  (as corridas continuam ocultas: use mostrar)
//   npm run admin -- banidos               lista os banimentos
// Acrescente --local para mexer no banco do wrangler dev.
import { execFileSync } from 'node:child_process';

const args = process.argv.slice(2);
const local = args.includes('--local');
const [cmd, ...resto] = args.filter((a) => a !== '--local');

const txt = (s) => `'${String(s).replace(/'/g, "''")}'`;
const ids = (xs) => {
  if (!xs.length || !xs.every((x) => /^\d+$/.test(x))) throw new Error('passe um ou mais ids (números)');
  return xs.join(', ');
};
const nome = () => {
  const n = resto.join(' ').trim();
  if (!n) throw new Error('passe o nome');
  return n.toLowerCase();
};
const agora = Date.now();

const sqls = {
  recentes: () => `SELECT id, datetime(criado / 1000, 'unixepoch') AS quando, nivel, nome, pais, tempo, pontos, abates, pts_abates, mortes, idas_hub, oculto FROM corridas ORDER BY criado DESC LIMIT ${Number(resto[0]) > 0 ? Number(resto[0]) : 30}`,
  ocultar: () => `UPDATE corridas SET oculto = 1 WHERE id IN (${ids(resto)})`,
  mostrar: () => `UPDATE corridas SET oculto = 0 WHERE id IN (${ids(resto)})`,
  'banir-nome': () => `INSERT OR IGNORE INTO banidos (tipo, valor, criado) VALUES ('nome', ${txt(nome())}, ${agora}); UPDATE corridas SET oculto = 1 WHERE lower(nome) = ${txt(nome())}`,
  'desbanir-nome': () => `DELETE FROM banidos WHERE tipo = 'nome' AND valor = ${txt(nome())}`,
  banidos: () => `SELECT tipo, valor, datetime(criado / 1000, 'unixepoch') AS quando FROM banidos ORDER BY criado DESC`,
};

if (!sqls[cmd]) {
  console.log(`comandos: ${Object.keys(sqls).join(', ')}  (veja o topo de admin.mjs)`);
  process.exit(1);
}
let sql;
try { sql = sqls[cmd](); } catch (e) { console.error(e.message); process.exit(1); }
execFileSync('npx', ['wrangler', 'd1', 'execute', 'pato-placar', local ? '--local' : '--remote', '--command', sql], { stdio: 'inherit' });
