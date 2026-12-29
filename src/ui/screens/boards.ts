import { BRACKETS, bracketOf, GUILD_LINE, RAID_TRIES, WAR_TRIES, type Banner } from "../../core/guild";
import { localWords } from "../explain";
import { BOARDS, LOWER_WINS, parFor, parKey, showValue, type BoardId, type BoardView, type Row } from "../../core/boards";
import { eventsNow, TITLES, type GameEvent, type SoloEvent } from "../../core/events";
import { power } from "../../core/meta";
import { hashStr } from "../../core/rng";
import { pic } from "../pics";
import { mark, why } from "../tips";
import type { App } from "./app";
import { art, h, ic, n, screen, trouble, until } from "./dom";
import { EVEN_BOARD } from "../../core/ringers";
import { banner, bare, clockChip, face, fightRaid, owedPanel, pips } from "./guild";
import { rankedLabel, startsAt } from "./play";
import { seasonCard } from "./season";
import { myName } from "./store";

/** Starts a ranked solo event, or practice when the tries are used. */
async function startSolo(app: App, id: SoloEvent): Promise<void> { const left = id === "night" ? null : await app.provider.triesLeft(id, app.save, app.now()); app.play({ mode: id }, left === 0); }
const MODE: Record<string, string> = { daily: "mode_daily", hush: "job_still", weekly: "mode_weekly", night: "mode_night", deep: "mode_deep", ladder: "mode_war", war: "mode_war", raid: "mode_raid", season: "room_trophies" };
const TRIES: Partial<Record<string, number>> = { daily: 1, hush: 1, weekly: 3, war: WAR_TRIES, raid: RAID_TRIES };
const kit = (same: boolean) => why(same ? "word:samekit" : "word:yourgear", `g-kit ${same ? "same" : "own"}`, same ? "Same kit for all" : "Your gear counts");

// ------------------------------------------------------------------ everything that is on, in one place
export async function mountEvents(root: HTMLElement, app: App, seen?: Partial<Record<SoloEvent, BoardView>>): Promise<void> {
  const s = app.save, now = app.now(), g = app.guild, br = bracketOf(power(s, app.hall)), par = (b: SoloEvent) => parFor(b, parKey(b, now, br)), again = () => void mountEvents(root, app), v = seen ?? {};
  const list = eventsNow(now, g, s.id, { daily: v.daily?.left ?? null, weekly: v.weekly?.left ?? null }, { daily: par("daily"), weekly: par("weekly"), night: par("night") }, (b, x) => showValue(b, x)), solo = (e: GameEvent) => (e.id === "daily" || e.id === "weekly" || e.id === "night" ? e.id : null);
  const first = list.find((e) => e.open && e.id !== "season" && e.left !== 0 && (solo(e) || (g && s.lineOpen >= GUILD_LINE)))?.id;
  const button = (e: GameEvent): HTMLElement => {
    const b = (t: string, go: () => void, off = false) => h("button", { class: e.id === first ? "main go" : "side", disabled: off, "aria-label": `${t}: ${e.name}`, onclick: go }, t), id = solo(e);
    if (id) { const go = b(rankedLabel(e.left), () => void startSolo(app, id)); return e.left ? h("div.gorow", null, h("button.side", { onclick: () => app.play({ mode: id }, true), "aria-label": `Practice first: ${e.name}` }, "Practice first"), go) : go; }
    if (s.lineOpen < GUILD_LINE) return b(`Opens at line ${GUILD_LINE}`, () => {}, true);
    if (!g) return b("Join a guild", () => app.go("guild"));
    if (e.id === "season") return b("See the ladder", () => app.go("boards", "season"));
    if (!e.open) return e.id === "raid" ? b("See the raid", () => app.go("raid")) : b("Not open yet", () => {}, true);
    return e.id === "war" ? b("See the war", () => app.go("war")) : b(e.left ? `Fight, ${e.left} ${e.left === 1 ? "try" : "tries"}` : "More tomorrow", () => void fightRaid(app), !e.left);
  };
  const card = (e: GameEvent) => {
    const id = solo(e), you = id ? v[id]?.you ?? null : null, best = you ? you.value : -1, steps = id ? par(id).map((p) => p.value).sort((a, b) => a - b) : [];
    const trial = e.left === null ? (id === "night" ? h("span.g-chip", null, "No limit on tries") : null) : e.open ? pips(e.left, TRIES[e.id] ?? e.left, `${id ? "ranked " : ""}${e.left === 1 ? "try" : "tries"} left${e.id === "raid" ? " today" : ""}`) : null;
    return h("section.g-card.g-event", { class: `fr-plate ${e.id === "raid" ? "fr-red" : e.open ? "" : "fr-dark"}`, "aria-label": e.name }, h("div.g-art", null, pic(MODE[e.id], 112)), h("div.g-words", null, h("h2.withq", null, e.name, mark(e.id === "war" || e.id === "raid" ? `word:${e.id}` : `board:${e.id}`)), clockChip(e.open ? `${until(e.ms)} left` : `Opens in ${until(e.ms)}`), kit(e.kit.startsWith("Same"))),
      h("div.g-all", null, h("p", null, `${e.what}.`), (e.id === "daily" || e.id === "weekly") && e.open && (() => { const o = startsAt(app, e.id); return h("div.onnow", null, h("div.photo", null, art(o.pic, 96, "map")), h("b", null, o.text)); })(), e.state && h("p.gold", null, e.state + (e.id === "war" && g?.war?.rival.bot ? ", run by the game" : "")), (trial || you) && h("div.g-chips", null, trial, you && h("span.g-chip", null, `Your best: ${you.show}`)),
        h("ul.g-prizes", null, e.prizes.map((p, i) => { const won = id !== null && best >= steps[i]; return h("li.g-prize", { class: won ? "fr-ticket-used" : p.title ? "fr-ticket-gold" : "fr-ticket" }, h("span", null, p.need), h("b", null, won ? ic("check", 20, "Won") : pic("marks", 24), n(p.marks), h("span.sr", null, " marks")), p.title && h("span.gold", null, `${TITLES[p.title].name} title`)); })), button(e)));
  };
  const on = list.filter((e) => e.open), later = list.filter((e) => !e.open);
  screen(root, app, { title: "Contests", sub: "What is on now, and what you can win", back: "boards", tab: "boards", cls: `g ${seen ? "g-calm" : ""}` },
    owedPanel(root, app, again), on.map(card), seasonCard(app, "events"), later.length > 0 && [h("h2", null, "Later"), later.map(card)],
    h("p.note", null, "Prizes are marks for the guild hall, titles, and a trim on the guild's banner for a top three season. Gear and Power are never prizes, and no score or prize can be bought. All times follow UTC."));
  if (seen) return;
  const at = root.firstChild, got: Partial<Record<SoloEvent, BoardView>> = {}; let why = "";
  await Promise.all((["daily", "weekly", "night"] as const).map((b) => app.provider.board(b, s, now).then((x) => { got[b] = x; }, (e) => { why = (e as Error).message; })));
  if (root.firstChild !== at) return; // they moved on while it loaded
  const top = root.scrollTop; void mountEvents(root, app, got); root.scrollTop = top; if (why) app.toast(why);
}

// ------------------------------------------------------------------ leaderboards
const METAL = ["#c9764a", "#d5dde0", "#f0b94a"], METAL_NAME = ["Bronze", "Silver", "Brass"];
/** A bell to ring by beating a target. Dark until it is rung. */
function bell(i: number, rung: boolean): HTMLElement { const t = h("span.g-bellpic", { class: rung ? "rung" : "" }), c = rung ? METAL[i] : "#2c3d3c"; t.innerHTML = `<svg viewBox="0 0 48 50" width="58" height="60" aria-hidden="true"><path d="M24 3v5" stroke="${METAL[i]}" stroke-width="4" stroke-linecap="round"/><circle cx="24" cy="43" r="5" fill="${c}" stroke="${METAL[i]}" stroke-width="2.5"/><path d="M7 38c5-4 5-9 6-17 1-9 5-13 11-13s10 4 11 13c1 8 1 13 6 17z" fill="${c}" stroke="${METAL[i]}" stroke-width="2.5" stroke-linejoin="round"/><path d="M17 20c.6-4.500 2-6.500 4.500-7.500" stroke="#fff" stroke-opacity="${rung ? 0.7 : 0.15}" stroke-width="2.5" stroke-linecap="round" fill="none"/></svg>`; return t; }
/** A guild's banner on a board. Guilds start with this one, so it is right unless they changed it and the row does not say. */
const flagOf = (r: Row, app: App, size: number) => { const x = hashStr(r.id), b: Banner = r.id === app.guild?.id ? app.guild.banner : r.banner ?? { shape: x % 6, ink: (x >>> 4) % 6, ground: (x >>> 8) % 6, mark: (x >>> 12) % 8 }; return banner({ banner: b, trophies: r.id === app.guild?.id ? app.guild.trophies : undefined }, size); };
/** How far the next place is, in words. */
function gap(id: BoardId, me: Row, next: Row | undefined, name: string): string {
  if (!next) return "";
  const d = Math.abs(next.value - me.value), low = LOWER_WINS[id];
  if (id === "night") return `${n(Math.max(1, d))} ${Math.round(d) === 1 ? "second" : "seconds"} behind ${name}`;
  if (id === "deep") { const deep = Math.floor(next.value / 1e6) - Math.floor(me.value / 1e6); return deep > 0 ? `${deep} deeper to pass ${name}` : `${n(d)} points behind ${name}`; }
  if (id === "raid") { const tier = Math.floor(next.value / 1e9) - Math.floor(me.value / 1e9); return tier > 0 ? `${tier} ${tier === 1 ? "tier" : "tiers"} behind ${name}` : `${n(d)} damage behind ${name}`; }
  return d === 0 ? `Level with ${name}` : low ? `${n(d)} too loud to pass ${name}` : `${n(d)} behind ${name}`;
}
export async function mountBoards(root: HTMLElement, app: App, id: BoardId = "daily", back: 0 | 1 = 0): Promise<void> {
  const d = BOARDS.find((b) => b.id === id)!, group = d.kind, guilds = group === "guild", now = app.now(), body = h("div.g-board", null, h("p.note", null, "Loading scores")), foot = h("p.note"), mine = h("div.g-chips"), daily = id === "daily" || id === "hush", past = daily || id === "weekly" || id === "night";
  const groups = [["equal", "Same kit"], ["power", "Your gear"], ["guild", "Guilds"]] as const;
  const start = () => (id === "deep" ? app.go(app.save.lineOpen > 30 ? "deep" : "lines") : void startSolo(app, id === "hush" ? "daily" : (id as SoloEvent)));
  const play = h("button.main.go", { onclick: start }, id === "deep" ? "Go to the Deep Line" : rankedLabel(null)), also = h("button.side", { hidden: true, onclick: () => app.play({ mode: id === "hush" ? "daily" : (id as SoloEvent) }, true) }, "Practice first");
  screen(root, app, { title: "Boards", sub: group === "equal" ? "Only skill counts here" : group === "power" ? "Ranked with players of similar Power" : "Guilds of similar Power", tab: "boards", cls: "g", extra: h("button.g-cup", { onclick: () => app.go("events"), "aria-label": "Contests and prizes" }, pic("room_trophies", 40), h("span", null, "Contests")) },
    h("div.tabs.g-tabs", { role: "tablist" }, groups.map(([k, name]) => h("button", { role: "tab", "aria-selected": group === k, class: group === k ? "sel" : "", onclick: () => mountBoards(root, app, BOARDS.find((b) => b.kind === k)!.id) }, name))),
    h("div.g-picks", { role: "group", "aria-label": "Boards" }, BOARDS.filter((b) => b.kind === group).map((b) => h("button", { "aria-pressed": b.id === id, class: b.id === id ? "sel" : "", onclick: () => mountBoards(root, app, b.id) }, pic(MODE[b.id], 52), h("span", null, b.name.replace(/^Guild (.)/, (_, c: string) => c.toUpperCase()))))),
    h("section.g-head.fr-plate", null, h("p", null, `${localWords(d.line)}. `, mark(`board:${id}`)), group === "equal" && h("p.small", null, EVEN_BOARD), h("div.g-chips", null, kit(group === "equal"), h("span.g-chip", null, `By ${d.by.toLowerCase()}`), mine), !guilds && !back && h("div.gorow", null, also, play)),
    past && h("div.g-blinds", { role: "group", "aria-label": "Which board" }, ([0, 1] as const).map((b) => h("button", { "aria-pressed": b === back, class: b === back ? "sel" : "", onclick: () => mountBoards(root, app, id, b) }, daily ? (b ? "Yesterday" : "Today") : b ? "Last week" : "This week"))),
    body, foot);
  let v: BoardView;
  try { v = await app.provider.board(id, app.save, now, back); } catch (e) { const t = trouble((e as Error).message, () => void mountBoards(root, app, id, back)); t.classList.add("panel"); body.replaceChildren(t); return; }
  const lim = TRIES[id]; mine.replaceChildren(...(v.left !== null && lim ? [pips(v.left, lim, v.left === 1 ? "ranked try left" : "ranked tries left")] : !guilds && !back ? [h("span.g-chip", null, "No limit on tries")] : []));
  if (id !== "deep") { play.textContent = rankedLabel(v.left); also.hidden = !v.left; }
  const low = LOWER_WINS[id], pars = v.rows.filter((r) => r.par).sort((a, b) => (low ? b.value - a.value : a.value - b.value)), real = v.rows.filter((r) => !r.par).map((r, i) => (pars.length ? { ...r, rank: i + 1 } : r)), you = real.find((r) => r.you) ?? v.you, beat = (r: Row) => !!you && (low ? you.value <= r.value : you.value >= r.value);
  const kind = (r: Row) => (r.you ? (guilds ? "Your guild" : "You") : r.bot ? "Practice guild, run by the game" : ""), face1 = (r: Row, size: number) => (guilds ? flagOf(r, app, size) : face(r.id, app, size)), short = (r: Row) => (r.bot ? bare(r.name) : r.name);
  const watch = (r: Row, small = false) => app.watch && r.replay && h("button", { class: small ? "iconbtn" : "side watch", "aria-label": `Watch ${r.you ? "your run" : r.name}`, onclick: () => app.watch!(id, v.key, r.id) }, ic("replay", small ? 24 : 20), !small && "Watch");
  const top = real.length > 1 ? real.slice(0, 3) : [], rest = real.slice(top.length).filter((r) => top.length || !r.you), next = pars.find((r) => !beat(r)), at = you ? real.findIndex((r) => r.id === you.id) : -1, above = at > 0 && real[at - 1].rank === you!.rank - 1 ? real[at - 1] : undefined;
  const chase = you ? (above ? gap(id, you, above, short(above)) : at === 0 && real.length > 1 ? `Ahead of ${short(real[1])}` : next && !back ? `${METAL_NAME[pars.indexOf(next)]} bell next: ${next.show}` : pars.length ? "Every bell is rung" : "") : "";
  const podium = top.length > 1 && h("ol.g-podium", { "aria-label": "Top three" }, [1, 0, 2].filter((i) => top[i]).map((i) => { const r = top[i]; return h("li", { class: `p${i + 1} ${r.you ? "you" : ""}` }, face1(r, guilds ? (i ? 60 : 80) : i ? 58 : 76), h("b.g-name", null, r.you && !guilds ? myName(app, short(r)) : short(r)), h("b.num", null, r.show), r.bot ? h("span.small", null, "Practice guild") : r.you && h("span.small.gold", null, kind(r)), h("div.g-step", null, i + 1), !r.you && watch(r)); }));
  const bells = pars.length > 0 && h("section.g-bells.fr-plate.fr-dark", { "aria-label": "Bells to ring" }, h("div", null, pars.map((r, i) => h("div", { class: beat(r) ? "rung" : "" }, bell(i, beat(r)), h("b.num", null, r.show), h("span", null, beat(r) ? "Rung" : METAL_NAME[i])))), h("p.small.muted", null, mark("word:target"), " ", back ? "Targets set by the game" : low ? "A target to beat on each bell, set by the game. Lower is better" : "A target to beat on each bell, set by the game"));
  const pinned = you && h("section.g-mine.fr-plate.fr-lit", { "aria-label": guilds ? "Your guild" : "You" }, real.length > 1 && h("b.g-rank", null, you.rank), face1(you, 48), h("div.grow", null, h("h3", null, guilds ? you.name : app.save.cosmetics.plate ? myName(app) : "You"), chase && h("p.small", null, chase)), h("b.num", null, you.show), watch(you));
  const nobody = back ? h("p.note", null, "Nobody was ranked.") : pars.length ? h("p.note", null, `No score yet. Ring the ${METAL_NAME[0].toLowerCase()} bell first: ${pars[0].show}.`) : h("p.note", null, "No scores yet. Yours could be the first.");
  body.replaceChildren(...[podium, bells, rest.length > 0 && h("div.rows", null, rest.map((r) => h("div", { class: `${r.you ? "you" : ""} ${app.watch && r.replay && !r.you ? "fold" : ""}`, style: "--w:80px" }, h("span.rank", null, r.rank), face1(r, 44), h("div.grow", null, h("h3", null, r.you && !guilds ? myName(app, short(r)) : short(r)), kind(r) && h("p.small.muted", null, kind(r))), h("b.num", null, r.show), !r.you && watch(r, true)))), !real.length && nobody, pinned].filter((x): x is HTMLElement => !!x));
  foot.textContent = [guilds && v.note, v.bracket && `Your bracket is ${BRACKETS[v.bracket].name}`, app.watch && app.provider.online && past && !back && "Other players' runs can be watched once the board closes"].filter(Boolean).join(". ") + ".";
  if (foot.textContent === ".") foot.remove();
}
