import { BIOMES, BOSS_IDS, FOES, JOBS, RULES, type FoeId } from "../../core/data";
import { bossOf } from "../../core/lines";
import { EARNED } from "../../core/ringers";
import { BANNER_PARTS, BRACKETS, canDo, CATCH_UP_LEVELS, guildBracket, guildPower, GUILD_LINE, GUILD_MAX, hallBonus, hallLevel, MOTTOS, RAID_PAY, ROOM_IDS, ROOM_MAX, roomCost, roomGives, roomNext, ROOMS, SIGNALS, stopTotal, tenure, voteTally, WAR_PAY, WAR_TRIES, warStops, warTally, WEEKLY_MARKS, RAID_TRIES, type Banner, type Door, type Guild, type Member, type Role, type RoomId } from "../../core/guild";
import type { GuildAct } from "../../core/boards";
import { TITLES } from "../../core/events";
import { NO_HALL, power } from "../../core/meta";
import { hashStr } from "../../core/rng";
import { dayKey, msToNextDay, startRun, weekday } from "../../core/route";
import { turnsAt } from "../explain";
import { pic } from "../pics";
import { mark } from "../tips";
import type { App } from "./app";
import { myName } from "./store";
import { roomLook } from "./wardrobe";
import { bar, h, ic, moodOf, n, planOf, screen, still, sure, ticks, trouble, until } from "./dom";

const ROOM_ICON: Record<RoomId, string> = { armory: "armory", infirmary: "infirmary", belltower: "belltower", foundry: "hallfoundry", library: "library", kitchen: "kitchen", maproom: "maproom", trophies: "trophies" };
const COLORS = ["#d99a4e", "#4fa394", "#e0573f", "#cfd8dc", "#7f93a8", "#23384f"], COLOR_NAMES = ["Bronze", "Green", "Red", "Silver", "Slate", "Navy"];
const SHAPES = ["Point", "Swallowtail", "Square", "Shield", "Notched", "Pennant"], MARKS = ["Bell", "Star", "Rails", "Diamond", "Lantern", "Cross", "Tent", "Windows"];
const ROLE: Record<Role, string> = { keeper: "Keeper", warden: "Warden", ringer: "Ringer" };
const TRIM = ["#f0c24b", "#e3eaec", "#c9764a"];
/** A guild's banner, drawn from set shapes and colors. A top three season adds a trim. */
export function banner(g: { banner: Banner; trophies?: Guild["trophies"] }, size = 44): HTMLElement {
  const b = g.banner, ground = COLORS[b.ground], ink = COLORS[(b.ink === b.ground ? b.ink + 1 : b.ink) % 6], cuts = ["M4 2h24v26l-12 6-12-6z", "M4 2h24v32l-12-8-12 8z", "M4 2h24v30H4z", "M4 2h24v22c0 6-6 10-12 12C10 34 4 30 4 24z", "M4 2h24v32l-6-5-6 5-6-5-6 5z", "M4 2h24L16 36z"];
  const marks = ["M10 20c2-2 1-5 2-8a4 4 0 0 1 8 0c1 3 0 6 2 8z", "M16 7l3 7h7l-6 4 2 7-6-4-6 4 2-7-6-4h7z", "M8 10h16v4H8zM8 18h16v4H8z", "M16 8l8 8-8 8-8-8z", "M16 8a8 8 0 1 0 0 16 8 8 0 0 0 0-16zm0 5a3 3 0 1 1 0 6 3 3 0 0 1 0-6z", "M14 7h4v7h7v4h-7v7h-4v-7H7v-4h7z", "M9 23 16 8l7 15h-4l-3-7-3 7z", "M8 9h6v6H8zM18 9h6v6h-6zM8 18h6v6H8zM18 18h6v6h-6z"];
  const best = Math.min(...(g.trophies ?? []).map((x) => x.place), 99), trim = best <= 3 ? ` stroke="${TRIM[best - 1]}" stroke-width="2.5"` : "";
  const t = h("span", { style: "display:inline-flex;flex:none", "aria-hidden": "true" });
  t.innerHTML = `<svg viewBox="0 0 32 38" width="${Math.round(size * 0.84)}" height="${size}"><path d="${cuts[b.shape]}" fill="${ground}"${trim}/><path d="${marks[b.mark]}" fill="${ink}" stroke="#0e1718" stroke-width="1"/></svg>`;
  return t;
}
let busy = false;
type Spot = { x: number; y: number };
const middle = (e: Element | null): Spot => { const r = e?.getBoundingClientRect(); return r ? { x: r.left + r.width / 2, y: r.top + r.height / 2 } : { x: 0, y: 0 }; };
/** Coins fly out of a spot on the screen. Does nothing when movement is off. */
export function burst(at: Spot, name = "marks"): void {
  const d = document; if (d.querySelector(".still") || !d.body || (globalThis.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false)) return;
  const b = h("div.g-burst", { style: `left:${at.x}px;top:${at.y}px`, "aria-hidden": "true" }, Array.from({ length: 12 }, (_, i) => { const a = (i / 12) * 6.283, r = 70 + ((i * 37) % 50); return h("i", { style: `--x:${Math.round(Math.cos(a) * r)}px;--y:${Math.round(Math.sin(a) * r - 40)}px` }, pic(name, 30)); }));
  d.body.append(b); setTimeout(() => b.remove(), 750);
}
async function doIt(root: HTMLElement, app: App, a: GuildAct, good: string, redo: () => void, won?: () => void): Promise<void> {
  if (busy) return;
  busy = true; const here = still(root); let why = "";
  try { why = await app.provider.act(app.save, a, app.now()); if (!why) { app.persist(); await app.reload(); } } catch (e) { why = (e as Error).message; } finally { busy = false; }
  app.toast(why || good); if (here()) redo(); if (!why) won?.();
}
const me = (app: App) => app.guild?.members.find((m) => m.id === app.save.id);
const points = (x: number) => `${x} ${x === 1 ? "point" : "points"}`, count = (x: number, one: string, many = one + "s") => `${n(x)} ${x === 1 ? one : many}`;

// ------------------------------------------------------------------ small parts shared by the guild, contest and board screens
/** A practice guild's name without the label, for places that say so beside it. */
export const bare = (name: string) => name.replace(/^Practice: /, "");
/** A face for a member. The player's own is their Ringer; everyone else keeps one drawn from their id. */
export function face(id: string, app: App, size = 46): HTMLElement { const k = id === app.save.id ? app.save.ringer : EARNED[hashStr(id) % EARNED.length]; return h("div.plate.g-face", { style: `width:${size}px;height:${size}px`, "aria-hidden": "true" }, pic("face_" + k, size)); }
export const clockChip = (t: string) => h("span.g-chip", null, ic("clock", 18), t);
/** Tries as dots: full ones are left. */
export function pips(left: number, of: number, what = left === 1 ? "try left" : "tries left"): HTMLElement { return h("span.g-pips", { role: "img", "aria-label": `${left} ${what}` }, Array.from({ length: of }, (_, i) => h("i", { class: i < left ? "y" : "" })), h("b", null, `${left} ${what}`)); }
/** A plate that slides up over the screen. Tap outside it, or press Escape, to close. */
function sheet(name: string, close: () => void, cls: string, ...kids: Parameters<typeof h>[2][]): HTMLElement {
  const x = h("button.g-x", { "aria-label": "Close", onclick: close }, ic("close", 22));
  const el = h("div.g-sheet", { role: "dialog", "aria-modal": "true", "aria-label": name, onkeydown: (e: KeyboardEvent) => { if (e.key === "Escape") close(); } }, h("div.g-shade", { "aria-hidden": "true", onclick: close }), h("div.g-up", { class: cls }, x, ...kids));
  setTimeout(() => { if (el.isConnected) x.focus({ preventScroll: true }); }, 0);
  return el;
}
const prize = (marks: number, need: string, title = "") => h("div.g-prize.fr-ticket", null, h("span", null, need), h("b", null, pic("marks", 24), n(marks), h("span.sr", null, " marks")), title && h("span.gold", null, title));

/** Marks and titles won with the guild, waiting to be picked up. */
export function owedPanel(root: HTMLElement, app: App, redo: () => void): HTMLElement | null {
  const o = app.guild?.owed?.[app.save.id]; if (!o) return null;
  return h("section.fr-ticket-gold.g-owed", { "aria-label": "Prize waiting" }, h("div.line", null, pic("marks", 72), h("div.grow", null, h("p.g-big", null, `${n(o.marks)} marks`), h("p.small", null, o.why.join(". ")), o.titles.map((t) => h("p.small.gold", null, h("b", null, `New title: ${TITLES[t]?.name ?? t}`))))),
    h("button.main", { onclick: (e: Event) => { const at = middle(e.currentTarget as Element); void doIt(root, app, { a: "claim" }, `${n(o.marks)} marks collected`, redo, () => burst(at)); } }, "Collect"));
}

// ------------------------------------------------------------------ the hall, the week and signals
type Tab = "hall" | "week" | "signals";
function guildTabs(root: HTMLElement, app: App, tab: Tab | "members"): HTMLElement {
  const asks = canDo(me(app), "invite") ? app.guild!.requests.length : 0;
  return h("div.tabs.g-tabs", { role: "tablist" }, ([["hall", "Hall"], ["week", "This week"], ["members", "Members"], ["signals", "Signals"]] as const).map(([id, name]) => h("button", { role: "tab", "aria-selected": tab === id, "aria-label": id === "members" && asks ? `Members, ${asks} asking to join` : undefined, class: tab === id ? "sel" : "", onclick: () => (id === "members" ? app.go("members") : mountGuild(root, app, id)) }, name, id === "members" && asks > 0 && h("span.dot"))));
}
const who = (g: Guild) => (g.practice ? "Practice guild, run by the game" : g.members.some((m) => m.bot) ? "With practice players" : g.motto !== undefined ? MOTTOS[g.motto] : undefined);
export function mountGuild(root: HTMLElement, app: App, tab: Tab = "hall", room?: RoomId): void {
  const g = app.guild;
  if (!g) return void mountFindGuild(root, app);
  screen(root, app, { title: g.name, sub: `${BRACKETS[guildBracket(g)].name} bracket, ${n(guildPower(g))} Power`, line: who(g), why: "word:bracket", tab: "guild", lead: banner(g, 62), cls: `g ${tab === "hall" ? "g-hall" : "g-roomy"} ${tab === "hall" && app.stage ? "see" : ""} ${room ? "g-calm" : ""}` },
    guildTabs(root, app, tab), tab === "hall" ? hall(root, app, g, room) : tab === "week" ? week(root, app, g) : signals(root, app, g));
  if (tab === "hall" && app.stage) hang(root, app, room);
}
/** Keeps the level tags on the rooms of the 3D hall while this screen is up. */
function hang(root: HTMLElement, app: App, room?: RoomId): void {
  const st = app.stage!, here = still(root), tags = [...root.querySelectorAll<HTMLElement>("[data-room]")];
  st.view("guild", { focus: room });
  st.onPick = (id) => { if (here() && (ROOM_IDS as string[]).includes(id)) mountGuild(root, app, "hall", id as RoomId); };
  const gap = root.querySelector(".g-win"); // tags stay in the open part: once the page scrolls they must not lie over its plates
  const put = () => { if (!here()) return; const o = gap?.getBoundingClientRect(); for (const t of tags) { const q = st.at(t.dataset.room!), p = q && o && o.height > 0 && q.x > o.left && q.x < o.right && (q.y < o.top - 8 || q.y > o.bottom + 8) ? null : q; t.style.visibility = p ? "visible" : "hidden"; if (p) { const half = t.offsetWidth / 2 + 4, wide = globalThis.innerWidth || 0; t.style.left = `${Math.round(wide > half * 2 ? Math.max(half, Math.min(wide - half, p.x)) : p.x)}px`; t.style.top = `${Math.round(p.y)}px`; } } globalThis.requestAnimationFrame?.(put); };
  put();
}
let lastPlus: number | null = null;
/** A number that counts up when it has grown since it was last shown. */
function grown(to: number): HTMLElement {
  const from = lastPlus, b = h("b.g-plus", null, `+${n(to)}`), raf = globalThis.requestAnimationFrame; lastPlus = to;
  if (from === null || from >= to || !raf || document.querySelector(".still")) return b;
  const t0 = Date.now(), step = () => { const k = Math.min(1, (Date.now() - t0) / 600); b.textContent = `+${n(from + (to - from) * k)}`; if (k < 1 && b.isConnected) raf(step); }; raf(step); b.classList.add("up");
  return b;
}
function hall(root: HTMLElement, app: App, g: Guild, pick?: RoomId): (Node | null)[] {
  const m = me(app)!, now = app.now(), s = app.save, lead = canDo(m, "upgrade"), tally = voteTally(g), total = hallLevel(g), t = tenure(m.joined, now), left = WEEKLY_MARKS - m.marksWeek, give = Math.max(0, Math.min(left, s.marks)), twice = total < CATCH_UP_LEVELS;
  const plus = power(s, app.hall) - power(s, NO_HALL), at = (r?: RoomId) => mountGuild(root, app, "hall", r), b = app.hall, p1 = (x: number) => `${Math.round(x * 1000) / 10}%`, vals: Record<RoomId, string> = { armory: b.dmg ? p1(b.dmg) : "", infirmary: b.hp ? p1(b.hp) : "", belltower: b.bellTime ? p1(b.bellTime) : "", foundry: b.discount ? p1(b.discount) : "", library: b.xp ? p1(b.xp) : "", kitchen: b.heal ? p1(b.heal) : "", maproom: b.rerolls ? String(b.rerolls) : "", trophies: b.hazard ? p1(b.hazard) : "" };
  const gets = ROOMS.map((r) => ({ r, text: roomGives(r.id, g.rooms[r.id], t) })).filter((x) => x.text), days = Math.ceil((3 * 864e5 - (now - m.joined)) / 864e5);
  const givers = g.members.filter((x) => x.marksWeek > 0).sort((a, c) => c.marksWeek - a.marksWeek), most = Math.max(...Object.values(tally));
  const say = (r: (typeof ROOMS)[number]) => { const l = g.rooms[r.id], v = tally[r.id]; return `${r.name}, ${l ? `level ${l}` : "empty"}${v ? `, ${count(v, "vote")}` : ""}`; };
  const can = lead ? ROOM_IDS.filter((r) => g.rooms[r] < ROOM_MAX && g.fund >= roomCost(g.rooms[r] + 1)).sort((a, c) => tally[c] - tally[a] || g.rooms[a] - g.rooms[c])[0] : undefined; // one arrow, on the room to build next
  const marks = (r: RoomId) => [tally[r] > 0 && h("span.g-votes", { class: tally[r] === most ? "top" : "" }, ic("check", 14), tally[r]), r === can && h("span.g-ready", null, ic("up", 16))];
  const rooms = app.stage
    ? h("div.g-win", { role: "group", "aria-label": "Rooms in the hall" }, ROOMS.map((r) => h("button.g-tag", { "data-room": r.id, "data-hint": `room:${r.id}`, "aria-label": say(r), class: g.rooms[r.id] ? "" : "dim", onclick: () => at(r.id) }, h("span", null, r.name, h("b", null, g.rooms[r.id] || "Empty")), marks(r.id))))
    : h("div.g-house", { role: "group", "aria-label": "Rooms in the hall" }, h("div.g-roof", { "aria-hidden": "true" }), h("div.g-rooms", null, ROOMS.map((r) => h("button", { "data-hint": `room:${r.id}`, "aria-label": say(r), class: g.rooms[r.id] ? "" : "dim", onclick: () => at(r.id) }, h("span.g-lit", null, pic("room_" + r.id, 78)), h("b", null, r.name), h("span.g-lv", null, g.rooms[r.id] ? `Level ${g.rooms[r.id]}` : "Empty"), marks(r.id)))));
  return [
    owedPanel(root, app, () => at(pick)),
    h("div.g-sum", null, h("p", null, plus > 0 ? ["This hall gives you ", grown(plus), " Power"] : total ? "Its bonuses reach you bit by bit" : "This hall is empty. Build its first room"),
      gets.length > 0 && h("div.g-gems", null, gets.map(({ r, text }) => vals[r.id] && h("span", { role: "img", "aria-label": text }, h("i", { class: `g-${r.id}` }, ic(ROOM_ICON[r.id], 20)), vals[r.id])))),
    rooms,
    h("section.panel.g-marks", { "aria-label": "Give marks" }, h("div.line", null, pic("marks", 68), h("div.grow", null, h("p.g-big", null, `${n(g.fund)}`, h("small", null, "marks in the hall ", mark("mat:marks"))), h("p.small.muted", null, twice ? "Each one you give counts double now" : "Marks pay for the rooms"))),
      h("div.g-week", null, bar(m.marksWeek / WEEKLY_MARKS, "b", `${m.marksWeek} of ${WEEKLY_MARKS} given this week`), h("span", null, `You gave ${m.marksWeek} of ${WEEKLY_MARKS} this week`)),
      h("button.main", { disabled: give < 1, onclick: (e: Event) => { const spot = middle(e.currentTarget as Element); void doIt(root, app, { a: "donate", marks: give }, `${n(give * (twice ? 2 : 1))} marks added to the hall`, () => at(), () => burst(spot)); } }, give > 0 ? [pic("marks", 34), `Give ${n(give)} marks`] : left <= 0 ? "Given in full this week" : "Clear stops to earn marks"),
      givers.length > 0 && h("div.g-givers", null, h("span.small.muted", null, "Top givers this week"), h("div", null, givers.slice(0, 3).map((x) => h("div", null, face(x.id, app, 40), h("span", null, x.id === s.id ? "You" : x.name, h("b.num", null, n(x.marksWeek)))))))),
    h("details.g-more", null, h("summary", null, "How the bonuses work", ic("next", 18)),
      gets.length ? h("ul.gets", null, gets.map((x) => h("li", null, pic("room_" + x.r.id, 40), x.text)), plus > 0 && h("li.total", null, pic("power", 40), `${n(plus)} Power in total`)) : h("p", null, "Every room you build helps every member at once."),
      t < 1 && h("p.gold", null, `You are new, so you get ${Math.round(t * 100)}% of each bonus. All of it in ${count(Math.max(1, days), "day")}.`),
      h("ul.gets", null, h("li", null, pic("mode_line", 40), "Full bonus on lines, single stops, Long Night and raids"), h("li", null, pic("mode_war", 40), `Full bonus in the Bell War, up to ${n(BRACKETS[g.war?.bracket ?? guildBracket(g)].top)} Power`), h("li", null, pic("mode_daily", 40), "Daily Bell and Weekly Line: everyone is equally strong. Extra experience and materials still arrive"))),
    pick ? roomSheet(root, app, g, pick, () => at()) : null,
  ];
}
function roomSheet(root: HTMLElement, app: App, g: Guild, at: RoomId, close: () => void): HTMLElement {
  const m = me(app)!, s = app.save, d = ROOMS.find((r) => r.id === at)!, lv = g.rooms[at], full = lv >= ROOM_MAX, cost = roomCost(lv + 1), lead = canDo(m, "upgrade"), mine = g.votes[s.id] === at, votes = voteTally(g)[at], t = tenure(m.joined, app.now()), now = roomGives(at, lv, t), redo = () => mountGuild(root, app, "hall", at);
  const build = (e: Event) => { const spot = middle(e.currentTarget as Element); void doIt(root, app, { a: "upgrade", room: at }, `${d.name} is level ${lv + 1}`, redo, () => { if (app.stage) app.stage.play("build", at); else burst(spot, "room_" + at); }); };
  return sheet(d.name, close, "fr-plate fr-screws",
    h("div.g-roomtop", null, h("div.g-shot", { class: lv ? "" : "dim" }, pic("room_" + at, 104)), h("div.grow", null, h("h2.withq", null, d.name, mark(`room:${at}`)), h("p.small.muted", null, d.does), h("p.g-lvl", null, lv ? `Level ${lv}` : "Not built yet", lv > 0 && h("small", null, ` of ${ROOM_MAX}`)))), ticks(lv, ROOM_MAX),
    h("div.g-next", null, h("div", null, h("span", null, "Gives you now"), h("b", { class: now ? "" : "muted" }, now || "Nothing yet")), !full && ic("next", 22), !full && h("div.new", null, h("span", null, "Next level adds"), h("b", null, roomNext(at, lv)))),
    full ? h("p.good", null, "This room is complete") : [
      h("div.g-week", null, bar(g.fund / cost, "b", `${n(Math.min(g.fund, cost))} of ${n(cost)} marks`), h("span", null, g.fund >= cost ? `Costs ${n(cost)} marks. The hall has ${n(g.fund)}` : `${n(g.fund)} of ${n(cost)} marks. ${n(cost - g.fund)} to go`)),
      lead ? h("button.main", { disabled: g.fund < cost, onclick: build }, g.fund < cost ? `Needs ${n(cost - g.fund)} more marks` : `${lv ? "Raise" : "Build"} the ${d.name}`) : h("button.main", { "aria-pressed": mine, disabled: mine, onclick: () => doIt(root, app, { a: "vote", room: at }, `You voted for the ${d.name}`, redo) }, mine ? "This room has your vote" : "Vote for this room"),
      h("p.small.muted.g-mid", null, votes ? `${count(votes, "vote")} to build this next` : lead ? "No votes for this room yet" : "The Keeper and Wardens build what gets votes")],
    roomLook(root, app, at, redo));
}
/** A guild contest as a big picture card. */
function poster(o: { key: string; pic: string; name: string; chip: string; line: string; cls?: string; body?: Parameters<typeof h>[2]; go: string; on: () => void; main?: boolean }): HTMLElement {
  return h("section.g-card", { class: o.cls ?? "fr-plate", "aria-label": o.name }, h("div.g-art", null, pic(o.pic, 112)), h("div.g-words", null, h("h2.withq", null, o.name, mark(o.key)), clockChip(o.chip), h("p", null, o.line)), h("div.g-all", null, o.body, h("button", { class: o.main ? "main" : "side", onclick: o.on }, o.go)));
}
export const BOSSES: FoeId[] = BOSS_IDS;
/** Who waits in this week's raid. Read from the same run the fight starts, so the picture is always right. */
function raidBoss(app: App, g: Guild): FoeId { try { return bossOf(startRun(app.save, { mode: "raid", now: app.now(), raid: { bracket: guildBracket(g), tier: g.raid!.tier } }).offers[0].spec); } catch { return "haulback"; } }
function week(root: HTMLElement, app: App, g: Guild): (Node | null)[] {
  const now = app.now(), day = weekday(now), tonight = msToNextDay(now), monday = tonight + (6 - day) * 864e5, w = day >= 3 && g.war ? g.war : null, r = g.raid, raidOn = day <= 2 && !!r && !r.broken, id = app.save.id;
  const raidLeft = r ? RAID_TRIES - (r.tries[`${id}|${dayKey(now)}`] ?? 0) : 0, warLeft = w ? WAR_TRIES - (w.tries[id] ?? 0) : 0, t = w ? warTally(w) : null, done = g.goals.filter((q) => q.paid).length, boss = r ? FOES[raidBoss(app, g)] : FOES.haulback;
  const GOAL = { stops: "mode_single", chorus: "mode_daily", hazard: "firebomb", rescued: "job_escort", jobs: "mode_line" } as const;
  const war = poster({ key: "word:war", pic: "mode_war", name: "Bell War", chip: w ? `${until(monday)} left` : day >= 3 ? `Next: ${turnsAt(10, now)}` : `Opens in ${until(tonight + (2 - day) * 864e5)}`, line: w && t ? (t.ours > t.theirs ? "You are ahead" : t.ours < t.theirs ? "You are behind" : "It is a tie") : day >= 3 ? "No rival this week. A guild needs three members when the war starts" : "Two guilds fight over nine stops",
    body: w && t && [h("div.g-mini", null, banner(g, 44), h("b", null, t.ours), h("span", null, "to"), h("b", null, t.theirs), banner(w.rival, 44), h("span.small.muted", null, w.rival.bot ? `${bare(w.rival.name)}, a practice guild` : w.rival.name))], go: w ? (warLeft > 0 ? `Pick a stop (${warLeft} left)` : "See the map") : "How it works", main: !!w && warLeft > 0, on: () => (w ? app.go("war") : app.toast(day >= 3 ? `Get to three members, and a rival comes ${turnsAt(10, now)}` : `It opens ${turnsAt(3, now)}, your time. Each member gets three tries`)) });
  const raid = r && poster({ key: "word:raid", pic: "foe_" + boss.id, cls: "fr-plate fr-red", name: `Raid, tier ${r.tier}`, chip: raidOn ? `${until(tonight + (2 - day) * 864e5)} left` : `Back in ${until(monday)}`, line: r.broken ? `${boss.name} is down` : raidOn ? `${boss.name} has ${Math.ceil((100 * r.left) / r.pool)}% health left` : `${boss.name} got away this week`,
    body: raidOn && health(r.left, r.pool), go: raidOn ? (raidLeft > 0 ? `Join the fight (${raidLeft} left)` : "See who hit hardest") : "See who hit hardest", main: raidOn && raidLeft > 0, on: () => app.go("raid") });
  const goals = h("section.g-card.fr-plate", { "aria-label": "Shared goals" }, h("div.g-art", null, pic("guildhall", 112)), h("div.g-words", null, h("h2", null, "Shared goals"), clockChip(`${until(monday)} left`), h("p", null, `${done} of ${g.goals.length} done. Each one pays the hall 120 marks`)),
    h("div.g-all", null, h("ul.g-goals", null, g.goals.map((q) => h("li", { class: q.paid ? "done" : "" }, pic(GOAL[q.k], 44), h("div.grow", null, h("p", null, q.text), bar(q.n / q.goal, "b", `${n(q.n)} of ${n(q.goal)}`)), q.paid ? h("b.good", null, ic("check", 22, "Done")) : h("b.num", null, n(q.n))))), h("button.side", { onclick: () => app.go("lines") }, "Ride a line for these")));
  return [owedPanel(root, app, () => mountGuild(root, app, "week")), h("div.g-cols", null, day <= 2 ? [raid, war] : [war, raid], goals),
    h("button.side.g-wide", { onclick: () => app.go("events") }, "All contests and prizes"),
    g.log.length > 0 ? h("details.g-more", null, h("summary", null, "Lately in the guild", ic("next", 18)), h("ul", null, g.log.slice(0, 8).map((l) => h("li", null, l.text)))) : null];
}
const SAY: [string, number[]][] = [["Hello", [0, 1, 2, 17, 19, 23]], ["Bell War", [3, 4, 7, 8, 13, 14, 21]], ["Raid and goals", [5, 6, 12, 20, 22]], ["Hall and plans", [9, 10, 11, 15, 16, 18]]];
function signals(root: HTMLElement, app: App, g: Guild): Node[] {
  const day = weekday(app.now()), send = (i: number) => h("button.g-reply", { onclick: () => doIt(root, app, { a: "signal", s: i }, "Sent", () => mountGuild(root, app, "signals")) }, SIGNALS[i]), quick = [0, 1, 2, ...(day <= 2 ? [5, 6] : [3, 8]), 20], bots = new Set(g.members.filter((m) => m.bot).map((m) => m.id));
  const ago = (at: number) => { const m = Math.max(0, Math.floor((app.now() - at) / 6e4)); return m < 1 ? "now" : m < 60 ? `${m} min ago` : m < 1440 ? `${Math.floor(m / 60)} h ago` : `${count(Math.floor(m / 1440), "day")} ago`; };
  return [h("div.g-cols", null,
    h("div.g-chat", { "aria-label": "Signals", role: "log" }, g.signals.length ? g.signals.slice(0, 12).reverse().map((x) => { const mine = x.member === app.save.id; return h("div", { class: mine ? "mine" : "" }, face(x.member, app, 44), h("div.g-say", null, h("p.g-who", null, mine ? "You" : x.name, bots.has(x.member) && ", practice player", h("span", null, ago(x.at))), h("p", null, SIGNALS[x.s]))); }) : h("div.g-quiet", null, banner(g, 72), h("p", null, "Quiet so far. Pick a line and say hello."))),
    h("div", null, h("div.g-replies", { role: "group", "aria-label": "Quick replies" }, quick.map(send)),
    h("details.g-more", null, h("summary", null, "More to say", ic("next", 18)), SAY.map(([t, l]) => [h("h3", null, t), h("div.g-replies", null, l.map(send))]))))];
}

// ------------------------------------------------------------------ joining
/** Rows of banner parts to tap. Changes b in place and calls paint. */
function bannerPicker(b: Banner, paint: () => void): Node[] {
  const fills: (() => void)[] = [], swatch = (i: number) => ({ el: h("i.swatch", { style: `background:${COLORS[i]}` }), name: COLOR_NAMES[i] });
  const part = (k: keyof Banner, label: string, draw: (i: number) => { el: Node; name: string }) => {
    const row = h("div.picks", { role: "group", "aria-label": label });
    const fill = () => row.replaceChildren(...Array.from({ length: BANNER_PARTS[k] }, (_, i) => { const x = draw(i), same = k === "ink" && i === b.ground; return h("button", { class: b[k] === i ? "sel" : "", "aria-pressed": b[k] === i, "aria-label": x.name, disabled: same, onclick: () => { b[k] = i; if (b.ink === b.ground) b.ink = (i + 1) % 6; fills.forEach((f) => f()); paint(); } }, x.el); }));
    fills.push(fill); return [h("p.small.muted", null, label), row];
  };
  const out = [part("shape", "Shape", (i) => ({ el: banner({ banner: { ...b, shape: i } }, 38), name: SHAPES[i] })), part("mark", "Symbol", (i) => ({ el: banner({ banner: { ...b, mark: i } }, 38), name: MARKS[i] })), part("ground", "Cloth color", swatch), part("ink", "Symbol color", swatch)].flat();
  fills.forEach((f) => f()); return out;
}
export async function mountFindGuild(root: HTMLElement, app: App): Promise<void> {
  const s = app.save, online = app.provider.online, shut = s.lineOpen < GUILD_LINE, pw = power(s, app.hall), list = h("div", null, h("p.note", null, "Looking for guilds"));
  const seed = hashStr(s.id + s.name), look: Banner = { shape: seed % 6, ground: (seed >>> 4) % 6, ink: ((seed >>> 4) + 3) % 6, mark: (seed >>> 8) % 8 }; if (look.ink === look.ground) look.ink = (look.ink + 1) % 6;
  const view = h("div.g-live"), title = h("p.g-live-name"), paint = () => { view.replaceChildren(banner({ banner: look }, 108)); title.textContent = name.value.trim() || "Your guild"; };
  const name = h("input.field", { id: "guildname", maxlength: 20, placeholder: "Guild name", "aria-label": "Guild name", autocomplete: "off", oninput: () => paint() }) as HTMLInputElement, code = h("input.field", { id: "guildcode", maxlength: 12, placeholder: "Eight letters", "aria-label": "Invite code", autocomplete: "off", autocapitalize: "characters", spellcheck: "false" }) as HTMLInputElement;
  const open = () => app.go("guild"), again = () => void mountFindGuild(root, app);
  const made = async () => { if (!app.guild) return; try { await app.provider.act(app.save, { a: "settings", banner: look }, app.now()); await app.reload(); } catch { /* the guild stands; the banner can be changed later */ } open(); };
  screen(root, app, { title: "Find a guild", sub: `Up to ${GUILD_MAX} players share one hall`, why: "word:guild", tab: "guild", cls: "g" },
    h("section.g-hero.fr-plate.fr-screws", null, h("div.g-heropic", null, pic("guildhall", 340, "", 170)), h("div.g-perks", null, [["power", "A hall that makes everyone stronger"], ["mode_war", "A Bell War every week"], ["mode_raid", "Raids fought together"]].map(([i, t]) => h("div", null, pic(i, 48), h("span", null, t))))),
    shut && h("p.g-shut", null, ic("lock", 22), `Guilds open when you reach line ${GUILD_LINE}`),
    h("h2", null, online ? "Open guilds" : "Practice guilds"), !online && h("p.note.g-tight", null, "Run by the game, so you can try the hall, raid and war on your own."), list,
    online && [h("h2", null, "Have a code?"), h("div.pair", null, code, h("button.side.fix", { disabled: shut, onclick: () => doIt(root, app, { a: "code", code: code.value }, "Welcome in", () => (app.guild ? open() : undefined)) }, "Join"))],
    h("h2.withq", null, "Start your own", mark("word:keeper")),
    h("section.fr-ticket.g-start", { "aria-label": "Start your own guild" }, h("div.line", null, view, h("div.grow", null, title, name)), h("details", null, h("summary", null, "Design the banner", ic("next", 18)), bannerPicker(look, () => paint())),
      h("button.main", { disabled: shut, onclick: () => doIt(root, app, { a: "create", name: name.value }, "Your guild is open", () => void made()) }, "Start"), h("p.small.muted.g-mid", null, online ? "You become its Keeper" : "You become its Keeper. Practice players join on this device")));
  paint();
  const card = (g: Guild): HTMLElement => {
    const asked = g.requests.some((r) => r.id === s.id), weak = pw < g.minPower, ask = g.join === "request", br = BRACKETS[guildBracket(g)], gives = power(s, hallBonus(g, { joined: 0 } as Member, app.now())) - power(s, NO_HALL);
    return h("section.g-find.fr-plate", { "aria-label": g.name }, h("div.line", null, banner(g, 84), h("div.grow", null, h("h3", null, bare(g.name)), h("p.small.muted", null, g.practice ? "Practice guild, run by the game" : MOTTOS[g.motto ?? -1] ?? "No motto"), h("p.g-gain", null, pic("power", 30), gives > 0 ? h("span", null, h("b", null, `+${n(gives)}`), " Power from its hall") : "Its hall is still empty"))),
      h("div.g-facts", null, h("span.pwhy", { "data-why": "word:bracket", role: "button", tabindex: 0, "aria-label": `${br.name} bracket. What is a bracket?` }, h("b", null, br.name), "bracket"), h("span", null, h("b", null, `${g.members.length}/${GUILD_MAX}`), "members"), h("button.side", { disabled: shut || weak || asked, "aria-label": `${asked ? "Asked" : weak ? `Needs ${n(g.minPower)} Power` : ask ? "Ask to join" : "Join"} ${g.name}`, onclick: () => doIt(root, app, { a: "join", id: g.id }, `Welcome to ${g.name}`, () => (app.guild ? open() : again())) }, asked ? "Asked" : weak ? `Needs ${n(g.minPower)}` : ask ? "Ask" : "Join")));
  };
  try { const gs = await app.provider.guilds(s, app.now()); list.replaceChildren(...(gs.length ? gs.map(card) : [h("p.note", null, "No open guilds yet. Start the first one below.")])); }
  catch (e) { const t = trouble((e as Error).message, again); t.classList.add("panel"); list.replaceChildren(t); }
}

// ------------------------------------------------------------------ members
type Ask = "" | "remove" | "keeper" | "leave" | "report";
export function mountMembers(root: HTMLElement, app: App, open = "", ask: Ask = ""): void {
  const g = app.guild; if (!g) return void mountFindGuild(root, app);
  const m = me(app)!, list = [...g.members].sort((a, b) => b.power - a.power), lead = canDo(m, "invite"), online = app.provider.online, redo = () => mountMembers(root, app), show = (id: string, a: Ask = "") => mountMembers(root, app, id, a), act = (a: GuildAct, good: string) => doIt(root, app, a, good, redo), now = app.now();
  const badge = (x: Member) => x.role !== "ringer" && h("span.g-role", { class: x.role }, ROLE[x.role]);
  const tools = (x: Member): HTMLElement | null => {
    if (ask === "remove") return sure(`Remove ${x.name} from the guild? Marks they gave stay in the hall.`, "Remove", () => act({ a: "remove", id: x.id }, `${x.name} was removed`), () => show(x.id));
    if (ask === "keeper") return sure(`Make ${x.name} the Keeper? You become a Warden, and only they can hand it back.`, "Hand over", () => act({ a: "role", id: x.id, role: "keeper" }, `${x.name} is now Keeper`), () => show(x.id));
    if (ask === "report") return sure(`Report the name ${x.name}? A person will look at it.`, "Report", () => void app.provider.report(x.id, "name").then((why) => { app.toast(why || "Reported. Thank you"); redo(); }), () => show(x.id));
    if (x === m) return null;
    const can = canDo(m, "remove") && x.role !== "keeper" && !(x.role === "warden" && m.role !== "keeper"), b = (t: string, go: () => void, c = "") => h("button.side", { class: c, onclick: go }, t);
    const all = [m.role === "keeper" && b(x.role === "warden" ? "Make Ringer" : "Make Warden", () => act({ a: "role", id: x.id, role: x.role === "warden" ? "ringer" : "warden" }, `${x.name} is now a ${x.role === "warden" ? "Ringer" : "Warden"}`)),
      m.role === "keeper" && !x.bot && b("Make Keeper", () => show(x.id, "keeper")), online && !x.bot && b("Report name", () => show(x.id, "report")), can && b("Remove", () => show(x.id, "remove"), "danger")];
    return all.some(Boolean) ? h("div.g-tools", null, all) : null;
  };
  const card = (x: Member) => { const days = Math.max(0, Math.floor((now - x.joined) / 864e5)), fact = (v: string, k: string) => h("div", null, h("b", null, v), h("span", null, k)), hit = g.raid?.hits.find((q) => q.member === x.id)?.score ?? 0;
    return sheet(x.name, redo, "fr-plate fr-screws", h("div.g-roomtop", null, face(x.id, app, 92), h("div.grow", null, h("h2", null, x === m ? "You" : x.name), h("p.muted", null, x.bot ? `Practice player. ${ROLE[x.role]}` : ROLE[x.role]), x.title && h("p.gold", null, x.title))),
      h("div.g-stats", null, fact(n(x.power), "Power"), fact(n(x.marksWeek), "marks this week"), fact(n(hit), "raid damage"), fact(days ? n(days) : "Today", days === 1 ? "day here" : days ? "days here" : "joined")), tools(x)); };
  const chosen = g.members.find((x) => x.id === open), quit = ask === "leave" && sheet("Leave the guild", redo, "fr-plate fr-red", h("div.g-roomtop", null, banner(g, 84), h("div.grow", null, sure(`Leave ${g.name}? Marks you gave stay here, and you lose the hall's bonuses.${m.role === "keeper" && g.members.some((x) => x !== m && !x.bot) ? " Another member becomes Keeper." : online || g.practice ? "" : " Your guild closes."}`, "Leave", () => doIt(root, app, { a: "leave" }, "You left the guild", () => app.go("guild")), redo))));
  screen(root, app, { title: g.name, sub: `${BRACKETS[guildBracket(g)].name} bracket, ${n(guildPower(g))} Power`, line: who(g), tab: "guild", lead: banner(g, 62), cls: `g g-roomy ${open || ask ? "g-calm" : ""}`, extra: canDo(m, "settings") && h("button.iconbtn", { onclick: () => app.go("guildset"), "aria-label": "Guild settings" }, ic("settings")) },
    guildTabs(root, app, "members"),
    lead && g.requests.map((x) => h("section.fr-ticket.g-asks", { "aria-label": `${x.name} asks to join` }, h("div.line", null, face(x.id, app, 54), h("div.grow", null, h("h3", null, `${x.name} asks to join`), h("p.small.muted", null, `${n(x.power)} Power${x.id.startsWith("bot-") ? ". Practice player" : ""}`))), h("div.g-two", null, h("button.side", { onclick: () => act({ a: "accept", id: x.id }, `${x.name} joined`) }, "Accept"), h("button.side.danger", { onclick: () => act({ a: "decline", id: x.id }, `${x.name} was turned down`) }, "Decline")))),
    h("p.g-count", null, h("b", null, `${g.members.length} of ${GUILD_MAX}`), " members", h("span", null, "Bars: marks this week")),
    h("div.rows.g-members", null, list.map((x, i) => h("button", { class: x === m ? "you" : "", onclick: () => show(x.id) }, h("span.rank", null, i + 1), face(x.id, app, 50), h("div.grow", null, h("h3", null, x === m ? myName(app, x.name) : x.name), h("div.g-tagline", null, badge(x), x === m && h("span", null, "You"), x.bot && h("span", null, "Practice")), h("div.g-week", null, bar(x.marksWeek / WEEKLY_MARKS, "b", `${n(x.marksWeek)} of ${WEEKLY_MARKS} marks this week`), h("span", null, n(x.marksWeek)))), h("div.g-pow", null, h("b", null, n(x.power)), h("span", null, "Power"))))),
    lead && online && g.code && h("section.fr-ticket.g-asks", { "aria-label": "Invite code" }, h("div.line", null, h("div.grow", null, h("p.small.muted", null, "Invite code. Lets anyone in at once"), h("p.code", null, `${g.code.slice(0, 4)} ${g.code.slice(4)}`)), h("button.side", { onclick: async () => { try { await navigator.clipboard.writeText(g.code!); app.toast("Copied"); } catch { app.toast(`The code is ${g.code}`); } } }, "Copy")), h("button.text", { onclick: () => act({ a: "newCode" }, "New code made. The old one is dead") }, "Make a new code")),
    lead && !online && h("p.note", null, g.join === "closed" ? "The door is closed, so nobody new will come." : g.join === "request" ? "Practice players ask to join, up to two a day." : "Practice players join by themselves, up to two a day."),
    h("button.text.g-leave", { onclick: () => show("", "leave") }, "Leave this guild"),
    chosen ? card(chosen) : null, quit);
}

// ------------------------------------------------------------------ settings, for the Keeper
interface Draft { name: string; banner: Banner; join: Door; minPower: number; motto: number }
export function mountGuildSet(root: HTMLElement, app: App): void {
  const g = app.guild; if (!g) return void mountFindGuild(root, app);
  if (!canDo(me(app), "settings")) return mountMembers(root, app);
  const d: Draft = { name: g.name, banner: { ...g.banner }, join: g.join, minPower: g.minPower, motto: g.motto ?? -1 }; if (d.banner.ink === d.banner.ground) d.banner.ink = (d.banner.ink + 1) % 6; // what is drawn already
  const was = JSON.stringify(d);
  const view = h("div.preview.fr-plate.fr-screws"), saveB = h("button.main", { onclick: () => void store() }, "Save changes") as HTMLButtonElement, back = () => app.go("members");
  const paint = () => { view.replaceChildren(banner({ banner: d.banner, trophies: g.trophies }, 104), h("div.grow", null, h("h2", { style: "margin:0" }, d.name.trim() || "No name"), h("p.muted", null, MOTTOS[d.motto] ?? "No motto"))); saveB.disabled = JSON.stringify(d) === was; };
  const store = async () => {
    if (busy) return;
    busy = true; let why = ""; const here = still(root);
    try {
      const { name, ...rest } = d;
      if (name.trim() !== g.name) why = await app.provider.act(app.save, { a: "rename", name }, app.now());
      if (!why) why = await app.provider.act(app.save, { a: "settings", ...rest, motto: rest.motto }, app.now());
      if (!why) { app.persist(); await app.reload(); }
    } catch (e) { why = (e as Error).message; } finally { busy = false; }
    app.toast(why || "Saved"); if (!why && here()) back();
  };
  const name = h("input.field", { id: "gname", maxlength: 20, value: g.name, "aria-label": "Guild name", autocomplete: "off", oninput: () => { d.name = name.value; paint(); } }) as HTMLInputElement;
  const motto = h("select.field", { id: "gmotto", "aria-label": "Motto", onchange: () => { d.motto = Number(motto.value); paint(); } }, h("option", { value: -1, selected: d.motto < 0 }, "No motto"), MOTTOS.map((t, i) => h("option", { value: i, selected: d.motto === i }, t))) as HTMLSelectElement;
  const pick = bannerPicker(d.banner, () => paint());
  const doors = h("div.rows", { role: "radiogroup", "aria-label": "Who can join" }), online = app.provider.online;
  const paintDoors = () => doors.replaceChildren(...([["open", "Open", online ? "Anyone with enough Power joins at once" : "Practice players join by themselves"], ["request", "Ask first", "You or a Warden accept each one"], ["closed", "Closed", online ? "Only people with your invite code" : "Nobody new joins"]] as [Door, string, string][]).map(([id, t, line]) => h("button", { role: "radio", "aria-checked": String(d.join === id), class: d.join === id ? "on" : "", onclick: () => { d.join = id; paintDoors(); paint(); } }, h("div.grow", null, h("h3", null, t), h("p.small.muted", null, line)), h("span.radio", { class: d.join === id ? "sel" : "" }))));
  const least = h("b.num", null, d.minPower ? n(d.minPower) : "None"), power0 = h("input", { type: "range", id: "gpower", min: 0, max: 15000, step: 250, value: d.minPower, oninput: () => { d.minPower = Number(power0.value); least.textContent = d.minPower ? n(d.minPower) : "None"; paint(); } }) as HTMLInputElement;
  screen(root, app, { title: "Guild settings", back: "members", tab: "guild", cls: "g" },
    view, h("h2", { style: "margin-top:14px" }, "Name"), h("div", { style: "margin:0 16px" }, name), h("h2", null, "Motto"), h("div", { style: "margin:0 16px" }, motto),
    h("h2", null, "Banner"), h("div.panel", null, pick), h("h2", null, "Who can join"), doors,
    h("div.panel", { style: "margin-top:10px" }, h("label", { for: "gpower", style: "display:flex;justify-content:space-between;gap:12px" }, h("h3", null, "Least Power to join"), least), power0), h("div.act", null, saveB));
  paintDoors(); paint();
}

// ------------------------------------------------------------------ Bell War and the raid
const place = (b: string) => BIOMES.find((x) => x.id === b)!.name;
/** Two colors that can always be told apart, taken from the banners. */
function sides(a: Banner, b: Banner): [string, string] { return [COLORS[a.ground], COLORS[b.ground !== a.ground ? b.ground : b.ink !== a.ground ? b.ink : (a.ground + 1) % 6]]; }
const tug = (a: number, b: number, label: string) => h("div.g-tug", { role: "img", "aria-label": label }, h("i", { style: `width:${a + b ? Math.max(a ? 4 : 0, Math.min(b ? 96 : 100, (100 * a) / (a + b))).toFixed(1) : 50}%` }));
export function mountWar(root: HTMLElement, app: App, sel?: number): void {
  const g = app.guild, w = g?.war; if (!g || !w) return mountGuild(root, app, "week");
  const stops = warStops(w.key, w.pair, w.bracket), t = warTally(w), left = Math.max(0, WAR_TRIES - (w.tries[app.save.id] ?? 0)), now = app.now(), ends = msToNextDay(now) + (6 - weekday(now)) * 864e5, open = !w.closed && weekday(now) >= 3, show = (i?: number) => mountWar(root, app, i), [us, them] = sides(g.banner, w.rival.banner);
  const need = (i: number) => stopTotal(w.theirs[i]) - stopTotal(w.ours[i]) + 1;
  const best = w.target !== null && t.held[w.target] !== "ours" ? w.target : stops.filter((x) => t.held[x.i] !== "ours").sort((a, b) => need(a.i) / a.points - need(b.i) / b.points)[0]?.i ?? null;
  const state = !open ? (t.ours > t.theirs ? "Your guild won" : t.ours < t.theirs ? "Your guild lost" : "It ended in a tie") : t.ours > t.theirs ? `Ahead by ${t.ours - t.theirs}` : t.ours < t.theirs ? `Behind by ${t.theirs - t.ours}` : "All tied";
  screen(root, app, { title: "Bell War", why: "word:war", sub: open ? `${until(ends)} left` : `Over. A new rival comes ${turnsAt(weekday(now) >= 3 ? 10 : 3, now)}`, back: "guild", tab: "guild", cls: `g g-war ${sel !== undefined ? "g-calm" : ""}` },
    h("section.g-versus.fr-plate.fr-dark", { style: `--us:${us};--them:${them}`, "aria-label": `${g.name} ${t.ours}, ${w.rival.name} ${t.theirs}` }, h("div.g-side", null, banner(g, 72), h("b", null, t.ours)), h("div.g-mid", null, h("span", { class: t.ours < t.theirs ? "bad" : t.ours > t.theirs ? "good" : "" }, state), tug(t.ours, t.theirs, "Points")), h("div.g-side", null, h("b", null, t.theirs), banner(w.rival, 72)), h("p", null, g.name), h("p", null, bare(w.rival.name), w.rival.bot && h("span.small.muted", null, "A practice guild, run by the game"))),
    h("div.g-map.fr-plate.fr-dark", { role: "group", "aria-label": "Nine stops", style: `--us:${us};--them:${them}` }, stops.map((x) => { const own = t.held[x.i], a = stopTotal(w.ours[x.i]), b = stopTotal(w.theirs[x.i]), name = planOf(x.spec).name.replace(/^The /, "");
      return h("button", { class: `${own ?? "free"} ${w.target === x.i ? "goal" : ""}`, "aria-label": `${planOf(x.spec).name}, ${place(x.spec.biome)}, ${points(x.points)}, ${own === "ours" ? "ours" : own === "theirs" ? "theirs" : "nobody holds it"}${w.target === x.i ? ", our target" : ""}`, onclick: () => show(x.i) }, pic("plan_" + planOf(x.spec).id, 130), h("i.g-tint"), h("span.g-worth", null, x.points), own && h("span.g-flag", null, banner(own === "ours" ? g : w.rival, 30)), h("span.g-place", null, w.target === x.i && ic("flag", 16), name), a + b > 0 && tug(a, b, `${n(a)} to ${n(b)}`)); })),
    h("div.g-under", null, pips(left, WAR_TRIES), best !== null && open && left > 0 ? h("button.main", { onclick: () => show(best) }, w.target === best ? `Take the target: ${planOf(stops[best].spec).name}` : `Best pick: ${planOf(stops[best].spec).name}, ${points(stops[best].points)}`) : h("p.muted", null, open ? (left ? "Every stop is ours. Tap one to raise its score" : "Your tries are used. Your guild plays on") : "")),
    h("div.g-prizes", null, prize(WAR_PAY.win, "Win", "War Ringer title"), prize(WAR_PAY.draw, "Draw"), prize(WAR_PAY.loss, "Lose")), h("p.note", null, "Tap a stop to play it. The guild with the higher total of its best three scores holds it."),
    sel !== undefined && stops[sel] ? stopTicket(root, app, g, stops[sel], left, open, () => show()) : null);
}
function stopTicket(root: HTMLElement, app: App, g: Guild, st: ReturnType<typeof warStops>[number], left: number, open: boolean, close: () => void): HTMLElement {
  const w = g.war!, at = st.i, a = stopTotal(w.ours[at]), b = stopTotal(w.theirs[at]), br = BRACKETS[w.bracket], job = JOBS[st.spec.job], mood = moodOf(st.spec), [us, them] = sides(g.banner, w.rival.banner), redo = () => mountWar(root, app, at);
  const go = () => { app.play({ mode: "war", war: { stop: st, bracket: w.bracket } }); };
  return sheet(planOf(st.spec).name, close, "fr-ticket g-stop", h("div.g-roomtop", null, h("div.g-shot", null, pic("plan_" + planOf(st.spec).id, 104)), h("div.grow", null, h("h2", null, planOf(st.spec).name), h("p.g-lvl", null, `${place(st.spec.biome)}, ${points(st.points)}`), w.target === at && h("p.gold", null, h("b", null, "Our target")))),
    h("div.line.g-job", null, pic("job_" + st.spec.job, 52), h("p", null, h("b", null, job.name), h("br"), job.brief)), mood && h("p.small", null, h("b.gold", null, `${mood.name}. `), mood.line), st.spec.rules.map((r) => h("p.small", null, h("b.gold", null, `${RULES[r].name}. `), RULES[r].brief)),
    h("div.g-duel", { style: `--us:${us};--them:${them}` }, banner(g, 40), h("b", null, n(a)), tug(a, b, "Best three scores"), h("b", null, n(b)), banner(w.rival, 40)),
    h("p.g-mid", { class: a > b ? "good" : "" }, h("b", null, a > b ? `We lead by ${n(a - b)}` : b > a ? `We need ${n(b - a + 1)} more to take it` : a ? "Tied. One more point takes it" : "First to score holds it")),
    w.ours[at].length > 0 && h("p.small.muted.g-mid", null, `Ours: ${w.ours[at].slice(0, 3).map((x) => `${x.member === app.save.id ? "you" : x.name} ${n(x.score)}`).join(", ")}`),
    h("div.g-mid", null, pips(left, WAR_TRIES)), h("button.main.go", { disabled: left <= 0 || !open, onclick: go }, !open ? "This war is over" : left > 0 ? "Play this stop" : "Your three tries are used"),
    power(app.save, app.hall) > br.top && h("p.small.muted.g-mid", null, `Your Power counts as ${n(br.top)} here, the most for ${br.name}`),
    open && canDo(me(app), "target") && h("button.text", { onclick: () => doIt(root, app, { a: "target", stop: w.target === at ? null : at }, w.target === at ? "Target cleared" : "Target set for everyone", redo) }, ic("flag", 20), w.target === at ? "Clear the target" : "Make this our target"));
}
/** The boss's shared health in ten chunks. */
const health = (left: number, pool: number) => h("div.g-health", { role: "img", "aria-label": `${n(left)} of ${n(pool)} health left` }, h("i", { style: `width:${((100 * left) / (pool || 1)).toFixed(1)}%` }), h("div", null, Array.from({ length: 10 }, () => h("s"))));
/** Starts the fight. provider.begin() takes the try, so a ride that can't start costs nothing. */
export function fightRaid(app: App): void { const g = app.guild!; app.play({ mode: "raid", raid: { bracket: guildBracket(g), tier: g.raid!.tier } }); }
export function mountRaid(root: HTMLElement, app: App): void {
  const g = app.guild, r = g?.raid; if (!g || !r) return mountGuild(root, app, "week");
  const now = app.now(), open = weekday(now) <= 2 && !r.broken, left = Math.max(0, RAID_TRIES - (r.tries[`${app.save.id}|${dayKey(now)}`] ?? 0)), bot = new Set(g.members.filter((m) => m.bot).map((m) => m.id)), boss = FOES[raidBoss(app, g)];
  screen(root, app, { title: `Raid, tier ${r.tier}`, why: "word:raid", sub: r.broken ? `Won. A harder one comes ${turnsAt(7, now)}` : open ? `${until(msToNextDay(now) + (2 - weekday(now)) * 864e5)} left` : `Back ${turnsAt(7, now)}`, back: "guild", tab: "guild", cls: "g" },
    owedPanel(root, app, () => mountRaid(root, app)),
    h("section.fr-plate.fr-red.g-boss", { class: r.broken ? "down" : "", "aria-label": boss.name }, h("div.g-beast", null, pic("foe_" + boss.id, 220, "", 200)), h("h2", null, boss.name), h("p", null, r.broken ? "Down for the week" : boss.line), health(r.left, r.pool), h("p.g-hp", null, h("b", null, n(r.left)), ` of ${n(r.pool)} health left`),
      open && pips(left, RAID_TRIES, left === 1 ? "try left today" : "tries left today"), h("button.main", { disabled: !open || left <= 0, class: open && left > 0 ? "go" : "", onclick: () => void fightRaid(app) }, r.broken ? "Won this week" : !open ? `Opens ${turnsAt(7, now)}` : left > 0 ? "Fight" : "More tries tomorrow")),
    h("div.g-prizes", null, prize(RAID_PAY, "If it falls, for all who fought", r.tier >= 3 ? "Raid Hand title" : ""), h("p.small.muted", null, "Every point you score comes off its health, even if you go down.")),
    h("h2", null, "Hits this week"), r.hits.length ? h("div.rows.g-hits", null, r.hits.slice(0, 30).map((x, i) => h("div", { class: x.member === app.save.id ? "you" : "" }, h("span.rank", null, i + 1), face(x.member, app, 48), h("div.grow", null, h("h3", null, x.member === app.save.id ? "You" : x.name, bot.has(x.member) && h("small", null, "Practice")), bar(x.score / r.hits[0].score, "d", `${n(x.score)} damage`)), h("b.num", null, n(x.score))))) : h("p.note", null, "Nobody has fought yet. Press Fight and go first."));
}
