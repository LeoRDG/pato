-- País do jogador, moderação (corridas ocultas e banimentos), índice para o limite global de envios e fim dos IPs
-- (a coluna ip some, com os hashes que já estavam lá). Aplicar uma vez no banco que já existe:
--   npx wrangler d1 execute pato-placar --remote --file=migrations/0002_moderacao.sql
-- (num banco novo o schema.sql já cria tudo isto)
ALTER TABLE corridas ADD COLUMN oculto INTEGER NOT NULL DEFAULT 0;
ALTER TABLE corridas ADD COLUMN pais TEXT NOT NULL DEFAULT '';
CREATE TABLE IF NOT EXISTS banidos (
  tipo   TEXT    NOT NULL,   -- 'nome' (o nome em minúsculas)
  valor  TEXT    NOT NULL,
  motivo TEXT    NOT NULL DEFAULT '',
  criado INTEGER NOT NULL,
  PRIMARY KEY (tipo, valor)
);
CREATE INDEX IF NOT EXISTS corridas_criado ON corridas (criado);
DROP INDEX IF EXISTS corridas_ip;
ALTER TABLE corridas DROP COLUMN ip;
