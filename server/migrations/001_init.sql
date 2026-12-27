-- Deadbell online record. Run once against an empty Neon database.
create table if not exists players (
  id text primary key,
  token_hash text not null unique,
  name text not null,
  save jsonb not null,
  guild text,
  version integer not null default 1,
  hidden boolean not null default false,
  strikes integer not null default 0,
  made bigint not null,
  seen bigint not null
);
create index if not exists players_guild on players (guild);

create table if not exists tickets (
  id text primary key,
  player text not null references players (id) on delete cascade,
  run jsonb not null,
  version text not null,
  made bigint not null,
  guild text
);
create index if not exists tickets_made on tickets (made);

create table if not exists tries (
  player text not null references players (id) on delete cascade,
  key text not null,
  n integer not null default 1,
  primary key (player, key)
);

create table if not exists scores (
  board text not null,
  key text not null,
  bracket text not null,
  player text not null references players (id) on delete cascade,
  name text not null,
  value double precision not null,
  at bigint not null,
  run jsonb,
  primary key (board, key, bracket, player)
);
create index if not exists scores_high on scores (board, key, bracket, value desc, at);
create index if not exists scores_low on scores (board, key, bracket, value asc, at);

create table if not exists guilds (
  id text primary key,
  name text not null,
  data jsonb not null,
  version integer not null default 1
);
create unique index if not exists guilds_name on guilds (lower(name));

create table if not exists reports (
  target text not null references players (id) on delete cascade,
  by_player text not null,
  why text not null,
  at bigint not null,
  done boolean not null default false,
  primary key (target, by_player)
);

create table if not exists hits (
  key text not null,
  slot bigint not null,
  n integer not null default 1,
  primary key (key, slot)
);

create table if not exists meta (
  key text primary key,
  value text not null
);
