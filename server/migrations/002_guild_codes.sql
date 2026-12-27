-- Finds a guild by its invite code.
create index if not exists guilds_code on guilds ((data->>'code'));
