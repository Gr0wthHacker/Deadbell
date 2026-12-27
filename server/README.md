# Deadbell online service

Boards, guilds and the checked player record. It runs as Vercel functions with a Neon Postgres database, and replays every submitted run through the same game code the phone uses.

## Files

| File | What it holds |
| --- | --- |
| `service.ts` | All the rules: accounts, run tickets, submissions, boards, guilds, the weekly turn |
| `move.ts` | Checks a save made offline before it becomes an online record |
| `store.ts` | The storage interface, and an in-memory version for tests |
| `neon.ts` | The Postgres version |
| `env.ts` | Reads settings and turns web requests into service calls |
| `entry.ts` | The one function that answers every call, the daily job included |
| `build.mjs` | Packs it into one file and writes Vercel's finished build format to `.vercel/output` |
| `local.mjs` | Runs the finished build on this computer, with nothing kept |
| `check.ts` | Walks through a live service and says what works |
| `migrations/` | The tables, then the index for invite codes. Run them in order |

## Switching it on

1. Create a Neon project and run `migrations/001_init.sql` and then `migrations/002_guild_codes.sql` in its SQL editor.
2. Create a Vercel project from this repository with `server` as the root directory. Leave "Include files outside the root directory" on, because the build reads `../src/core` and `../package.json`. `vercel.json` sets the rest.
3. Set the variables below in Vercel, for Production, and deploy.
4. Check it: `npx vite-node server/check.ts https://<the Vercel address>/api https://<where the game is served>`. It plays a short ride in real time and cleans up after itself, about two minutes.
5. Build the game with `VITE_API=https://<the Vercel address>/api`. Without it, the game uses the on-device boards.

| Variable | Value |
| --- | --- |
| `DATABASE_URL` | The pooled connection string from Neon |
| `CRON_SECRET` | A long random string. Vercel sends it with the daily job |
| `ALLOWED_ORIGINS` | Where the game is served from, separated by commas. For Android add `https://localhost` |

The service's version is `GAME_VERSION` in `src/core/boards.ts`, the same line the game is built with. A game from another version is told to update before it spends a try.

The daily job also closes seasons. A season is six weeks counted from Monday 28 December 2026, so the phone and the server agree on the end date without asking.

The daily job needs one Vercel cron slot. The free Neon and Vercel plans are enough for early testing.

## How a score is checked

1. `POST /run/start` stores a one-time ticket with the seed, stops and the player's strength from the server's record.
2. `POST /run/submit` takes the ticket, the stops chosen and the recorded inputs. The ticket is deleted as it is read.
3. A start can be repeated. The phone sends a mark with it, and the same mark brings back the same unfinished ticket, so a lost answer costs no try. A ticket comes back too when the server itself fails while reading a run.
4. The run is played again on the server. The claimed score must match, and the run must have taken at least as long in real time as it lasted in the game.
5. Experience, gear, materials and guild credit are written from the replayed result.

Five failed checks hide the account from boards. The player is told that scores are hidden while they are checked, and can go on playing. `reports` holds player reports for review. Set `hidden` on a player to take them off boards, and give them a generated name by changing `name`.

## Going online from a save made offline

`goOnline()` in `src/core/boards.ts` makes the record and sends the save to `POST /move`. It works once, and only while the online record has no runs. `move.ts` holds every number to the most that many runs could have earned: one line a run, full wins at top pay, and spending counted at the cheapest price. Runs themselves are held to 40 a day since the save was made. An honest save passes unchanged. Bought looks and titles do not move: looks come back from the store's own receipts, titles are earned again.

An edited save can still claim the best luck its runs allow. Equal-kit boards are not affected by that. Power boards are.

## Gear, prizes and replays

* `POST /act` with `{do, args}` makes every gear, depot and title change. The answer is the whole checked save. Buying in the scrap shop goes through here too (`shopBuy` with the day, restock and place it saw, such as `2026-12-28.0.3`): the server works out the same stock from its own clock and record, and refuses anything else.
* `/run/submit` pays board prizes (marks and titles) by the targets in `parFor`. If the game replaces those with `setPar`, the server must do the same.
* Guild prizes wait in the guild record until the member collects them with `{a: "claim"}`.
* `/board/<id>/1` is yesterday's or last week's board. Other players' runs can be watched there, and on the Deep Line at any time. Your own can always be watched. Replays from older versions are refused, because they would not play back the same.

## Before a public launch

* Load test `/run/submit`. Each replay costs processor time, so watch the function's duration limit.
* Add device or Play Games sign-in, so a lost phone does not mean a lost account.
* Add a "Delete my online record" button. `HttpProvider.remove()` does it, and Google Play asks for one in apps that make accounts.
* Add a small review page for reports and flagged runs.
