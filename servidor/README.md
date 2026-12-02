# Global leaderboard (Cloudflare Worker + D1)

This serves the game's per-level leaderboards: fastest clear and highest score. The game sends finished runs here when the global `placar_url` is set in GDevelop.

| Request | What it does |
|---|---|
| `POST <base>/comecar {nivel}` | Returns a signed run token. The game asks for it when a run starts. |
| `POST <base>` | Submits a finished run. The server checks it, recomputes the score and stores it. Returns `{ok, pontos, posicao_tempo, posicao_pontos}`. |
| `GET <base>/pais` | Returns the visitor's country (`{pais}`), so the game picks its language (Portuguese in Brazil, English elsewhere). Nothing is stored. |
| `GET <base>?nivel=Inferno&tipo=tempo\|pontos&n=20` | Returns the top `n` runs, showing each name's best (with country, deaths, hub trips and upgrades). Hidden runs are left out. |

Each run stores the country it was sent from (`pais`, the 2-letter code Cloudflare gives in `request.cf.country`; empty when unknown or Tor). The game shows it after the name.

## Checks on every submitted run
- **Signed token:** the run must carry a token from this server for the same level.
  - The game's time can't be shorter than the real time since the token was issued.
  - Each token is accepted only once.
  - Tokens expire after 7 days, so a level session can stay paused in the hub.
- **Score recomputed on the server:** uses the same formula as the game (`src/regras.js`). The game's own number is ignored.
- **Per-level sanity limits:** minimum time, maximum kills and maximum kill points.
- **Consistency checks** (no high minimum time, so a very fast real run still counts):
  - The boss must be dead: at least `pts_chefe_min` kill points.
  - Every kill is worth at least `pts_abate`.
  - Kills can't exceed `abates_por_segundo_max` per second of run.
  - Kill points can't exceed the level's `pts_chefe_max` plus `pts_por_segundo_max` per second. A fake short time can't come with a lot of points.
  - No upgrade above `upgrade_max`.
  - If you give a boss much more health, raise its `pts_chefe_max`, or real runs get refused.
- **Partial runs** (`valida: false`) are rejected.
- **No IP is stored.** Per-IP limits use Cloudflare's rate limiter, which only keeps short-lived counters (keyed by a hash of the IP), never anything in the database.
- **Rate limits** (generous, because a playtest room shares one IP):
  - Per IP: 10 submissions and 60 tokens per minute (`LIMITE_ENVIOS` and `LIMITE_TOKENS` in `wrangler.toml`).
  - Everyone together: 120 submissions per minute and 2,000 per hour (`src/regras.js`).
- **Origin:** only accepts requests from the game's own domain and the origins listed in `ORIGENS`. A POST with no `Origin` header (a script calling directly) is refused.
- Refused submissions are logged with the reason. Watch them live with `npx wrangler tail`.

If you change the score variables (`placar.*`, `placar_niveis.*`) in GDevelop, update `src/regras.js` to match. `tests/test_placar_token.py` fails if they drift apart.

## First deploy
Run these from this folder (`servidor/`):

1. Log in to Cloudflare:
   ```
   npx wrangler login
   ```
2. Create the database:
   ```
   npx wrangler d1 create pato-placar
   ```
   Copy the `database_id` it prints into `wrangler.toml`.
3. Create the tables:
   ```
   npx wrangler d1 execute pato-placar --remote --file=schema.sql
   ```
4. Set the token secret. Paste a long random string when asked; it's never stored in the repo:
   ```
   npx wrangler secret put PLACAR_SEGREDO
   ```
5. Check `routes` and `ORIGENS` in `wrangler.toml`.
   - The game (`pato.leorods.org`) is a separate static-assets Worker (`ci/wrangler.jsonc`, deployed on every push to `main`), so the leaderboard keeps its own subdomain, `placar.leorods.org`.
   - `deploy` creates that DNS record (type Worker) and its certificate. Don't create it by hand.
   - `ORIGENS` lists the game's address, so the Worker accepts requests from it.
6. Publish:
   ```
   npx wrangler deploy
   ```
7. In GDevelop, set the global `placar_url` to `https://placar.leorods.org/api/placar`, then promote to `main` as usual.

To check that it's working, open `https://placar.leorods.org/api/placar?nivel=Inferno` in the browser. It should return `{"nivel":"Inferno","tipo":"tempo","linhas":[]}`.

## Tests and running locally
- `npm test` runs the Worker against a local stand-in for D1 (Node's built-in SQLite, Node 22.5 or newer).
- `npx wrangler dev` runs the real Worker locally. Add `http://localhost:8765` to `ORIGENS` to test with a local export of the game.

## Updating a database created before moderation
Run this once, before deploying the new Worker. It adds the `oculto` and `pais` columns and the `banidos` table, and drops the old `ip` column with the hashes it held:
```
npx wrangler d1 execute pato-placar --remote --file=migrations/0002_moderacao.sql
```

## Viewing and moderating the data
`npm run admin -- <command>` runs against the production database. Nothing is deleted: hidden runs just stop showing.

| Command | What it does |
|---|---|
| `recentes [n]` | Latest runs, with id, country and whether they're hidden |
| `ocultar <id> [id...]` | Hides runs from the leaderboard |
| `mostrar <id> [id...]` | Shows them again |
| `banir-nome <nome>` | Hides that name's runs (any upper/lower case) and every future one |
| `desbanir-nome <nome>` | Lifts the ban. Runs stay hidden until you `mostrar` them |
| `banidos` | Lists the bans |

A banned player still gets a normal response, so they don't notice. Add `--local` to use the `wrangler dev` database. The D1 dashboard on Cloudflare shows the same data.

Limitation: names aren't accounts, so anyone can submit under any name.
