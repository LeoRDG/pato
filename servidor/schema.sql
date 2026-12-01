-- Placar do pato (D1). Aplicar: npx wrangler d1 execute pato-placar --remote --file=schema.sql
CREATE TABLE IF NOT EXISTS corridas (
  id         INTEGER PRIMARY KEY,
  token_id   TEXT    NOT NULL UNIQUE,   -- cada token de corrida só entra uma vez
  nivel      TEXT    NOT NULL,
  nome       TEXT    NOT NULL,
  tempo      REAL    NOT NULL,          -- segundos
  pontos     INTEGER NOT NULL,          -- recalculado no servidor
  abates     INTEGER NOT NULL,
  pts_abates INTEGER NOT NULL,
  dano       INTEGER NOT NULL,
  mortes     INTEGER NOT NULL,
  idas_hub   INTEGER NOT NULL,
  upgrades   TEXT    NOT NULL,          -- JSON com os níveis de upgrade (a build)
  criado     INTEGER NOT NULL,          -- ms desde 1970
  oculto     INTEGER NOT NULL DEFAULT 0, -- 1: não aparece no placar (moderação ou nome/IP banido)
  pais       TEXT    NOT NULL DEFAULT '' -- código ISO de 2 letras do país do IP (Cloudflare), '' se desconhecido
);
-- nenhum IP é guardado. Quem está banido continua enviando, mas as corridas entram ocultas (não percebe)
CREATE TABLE IF NOT EXISTS banidos (
  tipo   TEXT    NOT NULL,   -- 'nome' (o nome em minúsculas)
  valor  TEXT    NOT NULL,
  motivo TEXT    NOT NULL DEFAULT '',
  criado INTEGER NOT NULL,
  PRIMARY KEY (tipo, valor)
);
CREATE INDEX IF NOT EXISTS corridas_tempo  ON corridas (nivel, tempo);
CREATE INDEX IF NOT EXISTS corridas_pontos ON corridas (nivel, pontos);
CREATE INDEX IF NOT EXISTS corridas_criado ON corridas (criado);
-- banco criado antes da moderação: aplique migrations/0002_moderacao.sql
