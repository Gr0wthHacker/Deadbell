# Deadbell online service

Boards, guilds and the checked player record. It runs as Vercel functions with a Neon Postgres database, and replays every submitted run through the same game code the phone uses.

## Files

| File | What it holds |
| --- | --- |
| `service.ts` | All the rules: accounts, run tickets, submissions, boards, guilds, the weekly turn |
| `store.ts` | The storage interface, and an in-memory version for tests |
| `neon.ts` | The Postgres version |
| `env.ts` | Reads settings and turns web requests into service calls |
| `api/[...path].ts` | The one function that answers every call |
| `api/cron/turn.ts` | The daily job |
| `migrations/001_init.sql` | The tables |

## Switching it on

1. Create a Neon project and run `migrations/001_init.sql` in its SQL editor.
2. Create a Vercel project from this repository with `server` as the root directory, and turn on "Include files outside the root directory" so it can read `../src/core`.
3. Set the variables below in Vercel.
4. Build the game with `VITE_API=https://<the Vercel address>/api`. Without it, the game uses the on-device boards.
5. Open `/api/health`. It should answer `{"ok":true}`.

| Variable | Value |
| --- | --- |
| `DATABASE_URL` | The pooled connection string from Neon |
| `CRON_SECRET` | A long random string. Vercel sends it with the daily job |
| `GAME_VERSION` | The build's version. Scores from other versions are turned away |
| `ALLOWED_ORIGINS` | Where the game is served from, separated by commas. For Android add `https://localhost` |

The daily job needs one Vercel cron slot. The free Neon and Vercel plans are enough for early testing.

## How a score is checked

1. `POST /run/start` stores a one-time ticket with the seed, stops and the player's strength from the server's record.
2. `POST /run/submit` takes the ticket, the stops chosen and the recorded inputs. The ticket is deleted as it is read.
3. The run is played again on the server. The claimed score must match, and the run must have taken at least as long in real time as it lasted in the game.
4. Experience, gear, materials and guild credit are written from the replayed result.

Five failed checks hide the account from boards. `reports` holds player reports for review. Set `hidden` on a player to take them off boards, and give them a generated name by changing `name`.

## Before a public launch

* Load test `/run/submit`. Each replay costs processor time, so watch the function's duration limit.
* Add device or Play Games sign-in, so a lost phone does not mean a lost account.
* Add a small review page for reports and flagged runs.
