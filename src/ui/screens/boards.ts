import { BRACKETS, bracketOf, GUILD_LINE } from "../../core/guild";
import { BOARDS, parFor, parKey, showValue, type BoardId, type BoardView } from "../../core/boards";
import { eventsNow, TITLES, type GameEvent, type SoloEvent } from "../../core/events";
import { power } from "../../core/meta";
import type { App } from "./app";
import { h, ic, n, screen, trouble, until } from "./dom";
import { fightRaid, owedPanel } from "./guild";

/** Starts a ranked solo event, or practice when the tries are used. */
async function startSolo(app: App, id: SoloEvent): Promise<void> { const left = id === "night" ? null : await app.provider.triesLeft(id, app.save, app.now()); app.play({ mode: id }, left === 0); }
const tries = (x: number, what = "") => `${x} ${what}${x === 1 ? "try" : "tries"} left`;

// ------------------------------------------------------------------ everything that is on, in one place
export async function mountEvents(root: HTMLElement, app: App, seen?: Partial<Record<SoloEvent, BoardView>>): Promise<void> {
  const s = app.save, now = app.now(), g = app.guild, br = bracketOf(power(s, app.hall)), par = (b: SoloEvent) => parFor(b, parKey(b, now, br)), again = () => void mountEvents(root, app), v = seen ?? {};
  const list = eventsNow(now, g, s.id, { daily: v.daily?.left ?? null, weekly: v.weekly?.left ?? null }, { daily: par("daily"), weekly: par("weekly"), night: par("night") }, (b, x) => showValue(b, x)), solo = (e: GameEvent) => (e.id === "daily" || e.id === "weekly" || e.id === "night" ? e.id : null);
  const button = (e: GameEvent): HTMLElement => {
    const b = (t: string, go: () => void, off = false) => h("button.side", { disabled: off, "aria-label": `${t}: ${e.name}`, onclick: go }, t), id = solo(e);
    if (id) return b(e.left === 0 ? "Practice" : "Play", () => void startSolo(app, id));
    if (s.lineOpen < GUILD_LINE) return b(`Opens at line ${GUILD_LINE}`, () => {}, true);
    if (!g) return b("Join a guild", () => app.go("guild"));
    if (e.id === "season") return b("See the ladder", () => app.go("boards", "season"));
    if (!e.open) return e.id === "raid" ? b("See the raid", () => app.go("raid")) : b("Not open yet", () => {}, true);
    return e.id === "war" ? b(e.left ? "Play" : "See the war", () => app.go("war")) : b(e.left ? "Play" : "More tomorrow", () => void fightRaid(app), !e.left);
  };
  const card = (e: GameEvent) => {
    const id = solo(e), you = id ? v[id]?.you ?? null : null, best = you ? you.value : -1, steps = id ? par(id).map((p) => p.value).sort((a, b) => a - b) : [];
    const trial = e.left === null ? (id === "night" ? "No limit on tries" : "") : e.left > 0 ? tries(e.left, id ? "ranked " : "") : id ? "Ranked tries used" : e.id === "raid" ? "Both tries used today" : "All tries used";
    return h("section.panel.event", { "aria-label": e.name }, h("div.line.fold", null, h("div.plate", null, ic(e.icon)), h("div.grow", null, h("h2", { style: "margin:0" }, e.name), h("p.small.gold", null, e.open ? `Ends in ${until(e.ms)}` : `Opens in ${until(e.ms)}`)), button(e)),
      h("p", { style: "margin-top:10px" }, `${e.what}.`), h("p.small.muted", null, [e.kit, trial, you && `Your best is ${you.show}`].filter(Boolean).join(". ")), e.state && h("p.small", null, e.state + (e.id === "war" && g?.war?.rival.bot ? ", run by the game" : "")),
      h("ul.prizes", null, e.prizes.map((p, i) => { const won = id !== null && best >= steps[i]; return h("li", { class: won ? "won" : "" }, h("span", null, p.need), h("b", null, won ? ic("check", 16, "Won") : null, `${n(p.marks)} marks`, p.title && h("span.gold", null, `, title ${TITLES[p.title].name}`))); })));
  };
  const on = list.filter((e) => e.open), later = list.filter((e) => !e.open);
  screen(root, app, { title: "Contests", sub: "What is on now, and what you can win", back: "boards", tab: "boards" },
    owedPanel(root, app, again), on.map(card), later.length > 0 && [h("h2", null, "Later"), later.map(card)],
    h("p.note", null, "Prizes are marks for the guild hall, titles, and a trim on the guild's banner for a top three season. Gear and Power are never prizes, and nothing here is sold. All times follow UTC."));
  if (seen) return;
  const at = root.firstChild, got: Partial<Record<SoloEvent, BoardView>> = {}; let why = "";
  await Promise.all((["daily", "weekly", "night"] as const).map((b) => app.provider.board(b, s, now).then((x) => { got[b] = x; }, (e) => { why = (e as Error).message; })));
  if (root.firstChild !== at) return; // they moved on while it loaded
  const top = root.scrollTop; void mountEvents(root, app, got); root.scrollTop = top; if (why) app.toast(why);
}

// ------------------------------------------------------------------ leaderboards
export async function mountBoards(root: HTMLElement, app: App, id: BoardId = "daily", back: 0 | 1 = 0): Promise<void> {
  const d = BOARDS.find((b) => b.id === id)!, group = d.kind, now = app.now(), list = h("div.rows", null, h("div", null, "Loading scores")), foot = h("p.note"), mine = h("div"), daily = id === "daily" || id === "hush", past = daily || id === "weekly" || id === "night";
  const groups = [["equal", "Same kit"], ["power", "Your gear"], ["guild", "Guilds"]] as const;
  const start = () => (id === "deep" ? app.go("lines") : void startSolo(app, id === "hush" ? "daily" : (id as SoloEvent)));
  screen(root, app, { title: "Boards", sub: group === "equal" ? "Only skill counts here" : group === "power" ? "You are ranked with players of similar Power" : "Guilds of similar Power", tab: "boards" },
    h("button.panel.line.wideb", { onclick: () => app.go("events") }, ic("trophy"), h("div.grow", null, h("h3", null, "Contests"), h("p.small.muted", null, "What is on now, and what you can win")), ic("next", 18)),
    h("div.tabs", { role: "tablist" }, groups.map(([k, name]) => h("button", { role: "tab", "aria-selected": group === k, class: group === k ? "sel" : "", onclick: () => mountBoards(root, app, BOARDS.find((b) => b.kind === k)!.id) }, name))),
    h("div.pair", { style: "margin-bottom:12px" }, BOARDS.filter((b) => b.kind === group).map((b) => h("button.side.tight", { "aria-pressed": b.id === id, class: b.id === id ? "chosen" : "quiet", onclick: () => mountBoards(root, app, b.id) }, b.name))),
    h("div.panel", null, h("p", null, `${d.line}.`), h("p.small.muted", null, `Ranked by ${d.by.toLowerCase()}. ${d.tries}`), mine, group !== "guild" && !back && h("button.main", { style: "margin-top:12px", onclick: start }, id === "deep" ? "Go to the Deep Line" : `Play the ${id === "hush" ? "Daily Bell" : d.name}`)),
    past && h("div.pair", { style: "margin-bottom:10px" }, ([0, 1] as const).map((b) => h("button.side.tight", { "aria-pressed": b === back, class: b === back ? "chosen" : "quiet", onclick: () => mountBoards(root, app, id, b) }, daily ? (b ? "Yesterday" : "Today") : b ? "Last week" : "This week"))),
    list, foot);
  let v: BoardView;
  try { v = await app.provider.board(id, app.save, now, back); } catch (e) { list.replaceChildren(trouble((e as Error).message, () => void mountBoards(root, app, id, back))); return; }
  if (v.left !== null) mine.replaceChildren(h("p.small.gold", { style: "margin-top:6px" }, v.left > 0 ? tries(v.left, "ranked ") : "Ranked tries used. You can still practice"));
  const real = v.rows.some((r) => !r.par);
  list.replaceChildren(...(back && !real ? [h("div", null, "Nobody was ranked")] : v.rows.length ? v.rows.map((r) => h("div", { class: `${r.you ? "you" : ""} ${app.watch && r.replay ? "fold" : ""}`, style: "--w:80px" }, h("span.rank", null, r.par ? "" : r.rank), h("div.grow", null, h("h3", { class: r.par ? "muted" : "" }, r.name), r.you ? h("p.small.muted", null, group === "guild" ? "Your guild" : "You") : r.par ? h("p.small.muted", null, "A target to beat") : r.bot && h("p.small.muted", null, "Practice guild, run by the game")),
    h("b.num", { class: r.par ? "muted" : "" }, r.show), app.watch && r.replay && h("button.side.watch", { "aria-label": `Watch ${r.you ? "your run" : r.name}`, onclick: () => app.watch!(id, v.key, r.id) }, ic("replay", 20), "Watch"))) : [h("div", null, "No scores yet. Yours could be the first")]));
  foot.textContent = [v.note, v.bracket && `Your bracket is ${BRACKETS[v.bracket].name}`, app.watch && app.provider.online && past && !back && "Other players' runs can be watched once the board closes"].filter(Boolean).join(". ") + ".";
  if (foot.textContent === ".") foot.remove();
}
