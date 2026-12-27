import { BIOMES, JOBS, RULES } from "../../core/data";
import { BANNER_PARTS, BRACKETS, canDo, CATCH_UP_LEVELS, guildBracket, guildPower, GUILD_LINE, GUILD_MAX, hallLevel, MOTTOS, ROOM_IDS, ROOM_MAX, roomCost, roomGives, roomNext, ROOMS, SIGNALS, stopTotal, tenure, voteTally, WAR_TRIES, warStops, warTally, WEEKLY_MARKS, RAID_TRIES, type Banner, type Door, type Guild, type Member, type Role, type RoomId } from "../../core/guild";
import type { GuildAct } from "../../core/boards";
import { TITLES } from "../../core/events";
import { NO_HALL, power } from "../../core/meta";
import { dayKey, msToNextDay, weekday } from "../../core/route";
import type { App } from "./app";
import { bar, h, ic, n, screen, still, sure, ticks, trouble, until } from "./dom";

const ROOM_ICON: Record<RoomId, string> = { armory: "armory", infirmary: "infirmary", belltower: "belltower", foundry: "hallfoundry", library: "library", kitchen: "kitchen", maproom: "maproom", trophies: "trophies" };
const COLORS = ["#d99a4e", "#4fa394", "#e0573f", "#cfd8dc", "#7f93a8", "#a8c94a"], COLOR_NAMES = ["Bronze", "Green", "Red", "Silver", "Slate", "Lime"];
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
async function doIt(root: HTMLElement, app: App, a: GuildAct, good: string, redo: () => void): Promise<void> {
  if (busy) return;
  busy = true; const here = still(root); let why = "";
  try { why = await app.provider.act(app.save, a, app.now()); if (!why) { app.persist(); await app.reload(); } } catch (e) { why = (e as Error).message; } finally { busy = false; }
  app.toast(why || good); if (here()) redo();
}
const me = (app: App) => app.guild?.members.find((m) => m.id === app.save.id);
const points = (x: number) => `${x} ${x === 1 ? "point" : "points"}`, count = (x: number, one: string, many = one + "s") => `${n(x)} ${x === 1 ? one : many}`;

/** Marks and titles won with the guild, waiting to be picked up. */
export function owedPanel(root: HTMLElement, app: App, redo: () => void): HTMLElement | null {
  const o = app.guild?.owed?.[app.save.id]; if (!o) return null;
  return h("div.panel.prize", null, h("div.line", null, ic("trophy", 32), h("div.grow", null, h("h3", null, `${n(o.marks)} marks waiting for you`), o.why.map((t) => h("p.small.muted", null, t)), o.titles.map((t) => h("p.small.gold", null, `Title: ${TITLES[t]?.name ?? t}`)))),
    h("button.main", { style: "margin-top:12px", onclick: () => doIt(root, app, { a: "claim" }, `${n(o.marks)} marks collected`, redo) }, "Collect"));
}

// ------------------------------------------------------------------ the hall, the week and signals
type Tab = "hall" | "week" | "signals";
export function mountGuild(root: HTMLElement, app: App, tab: Tab = "hall", room?: RoomId): void {
  const g = app.guild;
  if (!g) return void mountFindGuild(root, app);
  const asks = canDo(me(app), "invite") ? g.requests.length : 0, bots = g.members.some((m) => m.bot);
  screen(root, app, { title: g.name, sub: `${BRACKETS[guildBracket(g)].name}, ${n(guildPower(g))} average Power`, line: g.practice ? "Practice guild, run by the game" : bots ? "With practice players" : g.motto !== undefined ? MOTTOS[g.motto] : undefined, tab: "guild", lead: banner(g, 50),
    extra: h("button.iconbtn.wideicon", { onclick: () => app.go("members"), "aria-label": `Members, ${g.members.length} of ${GUILD_MAX}${asks ? `, ${asks} asking to join` : ""}` }, ic("person", 20), `${g.members.length}/${GUILD_MAX}`, asks > 0 && h("span.dot")) },
    h("div.tabs", { role: "tablist" }, ([["hall", "Hall"], ["week", "This week"], ["signals", "Signals"]] as const).map(([id, name]) => h("button", { role: "tab", "aria-selected": tab === id, class: tab === id ? "sel" : "", onclick: () => mountGuild(root, app, id) }, name))),
    tab === "hall" ? hall(root, app, g, room) : tab === "week" ? week(root, app, g) : signals(root, app, g));
}
function hall(root: HTMLElement, app: App, g: Guild, pick?: RoomId): (Node | null)[] {
  const m = me(app)!, now = app.now(), s = app.save, lead = canDo(m, "upgrade"), tally = voteTally(g), total = hallLevel(g), t = tenure(m.joined, now), left = WEEKLY_MARKS - m.marksWeek, give = Math.max(0, Math.min(left, s.marks));
  const most = [...ROOM_IDS].sort((a, b) => tally[b] - tally[a])[0], at = pick ?? (tally[most] ? most : [...ROOM_IDS].sort((a, b) => g.rooms[a] - g.rooms[b])[0]), d = ROOMS.find((r) => r.id === at)!, lv = g.rooms[at], full = lv >= ROOM_MAX, cost = roomCost(lv + 1), mine = g.votes[s.id] === at;
  const plus = power(s, app.hall) - power(s, NO_HALL), redo = () => mountGuild(root, app, "hall", at), gets = ROOMS.map((r) => ({ r, text: roomGives(r.id, g.rooms[r.id], t) })).filter((x) => x.text);
  const givers = g.members.filter((x) => x.marksWeek > 0).sort((a, b) => b.marksWeek - a.marksWeek), week = givers.reduce((a, x) => a + x.marksWeek, 0), days = Math.ceil((3 * 864e5 - (now - m.joined)) / 864e5);
  const roof = h("div.roof", { "aria-hidden": "true" }); roof.innerHTML = '<svg viewBox="0 0 320 40" width="100%" height="40" preserveAspectRatio="none"><path d="M0 40 L18 22 H128 L160 2 L192 22 H302 L320 40z" fill="#1f3439"/></svg>';
  const word = (x: number) => (x === 0 ? "Empty" : x >= ROOM_MAX ? "Complete" : `Level ${x}`);
  return [
    owedPanel(root, app, redo),
    h("div.hallsum", null, h("div.grow", null, h("h3", null, plus > 0 ? `This hall gives you ${n(plus)} Power` : total ? "This hall is waking up" : "This hall is still dark"), h("p.small.muted", null, `${total} of ${ROOM_IDS.length * ROOM_MAX} room levels built. Tap a room`))),
    h("div.hall", null, roof, h("div.plan", { role: "group", "aria-label": "Rooms in the hall" }, ROOMS.map((r) => { const l = g.rooms[r.id]; return h("button", { class: `lit${l === 0 ? 0 : l < 7 ? 1 : l < 14 ? 2 : 3} ${r.id === at ? "pick" : ""}`, "aria-pressed": r.id === at, onclick: () => mountGuild(root, app, "hall", r.id) }, ic(ROOM_ICON[r.id], 26), h("b", null, r.name), h("span.small", { class: l ? "" : "muted" }, word(l)), tally[r.id] > 0 && h("span.votes", { "aria-label": count(tally[r.id], "vote") }, tally[r.id])); }))),
    h("div.panel", null, h("div.line", null, h("div.plate", null, ic(ROOM_ICON[at])), h("div.grow", null, h("h2", { style: "margin:0" }, d.name), h("p.small.muted", null, `${lv ? `Level ${lv} of ${ROOM_MAX}` : "Not built yet"}. ${d.does}`))), ticks(lv, ROOM_MAX),
      h("div.pays", null, h("div", null, h("span.muted", null, "Gives you now"), h("b", { class: roomGives(at, lv, t) ? "good" : "" }, roomGives(at, lv, t) || "Nothing yet")), !full && h("div", null, h("span.muted", null, "Next level adds"), h("b", null, roomNext(at, lv))), !full && h("div", null, h("span.muted", null, "Costs"), h("b", null, `${n(cost)} marks`))),
      full ? h("p.small.good", { style: "margin-top:10px" }, "This room is complete") : [bar(g.fund / cost, "b", `${n(Math.min(g.fund, cost))} of ${n(cost)} marks`), h("p.small.muted", { style: "margin:6px 0 12px" }, g.fund >= cost ? `The hall holds ${n(g.fund)} marks. Enough for this room` : `The hall holds ${n(g.fund)} marks. ${n(cost - g.fund)} to go`),
        lead ? h("button.main", { disabled: g.fund < cost, onclick: () => doIt(root, app, { a: "upgrade", room: at }, `${d.name} is level ${lv + 1}`, redo) }, `${lv ? "Raise" : "Build"} the ${d.name}`) : h("button.side", { style: "width:100%", "aria-pressed": mine, disabled: mine, onclick: () => doIt(root, app, { a: "vote", room: at }, `You voted for the ${d.name}`, redo) }, mine ? "This room has your vote" : "Vote for this room next")]),
    h("h2", null, "Marks"),
    h("div.panel", null, h("div.line", null, ic("marks", 32), h("div.grow", null, h("h3", null, `${n(g.fund)} marks in the hall`), h("p.small.muted", null, total < CATCH_UP_LEVELS ? `Marks count double until the hall has ${CATCH_UP_LEVELS} levels` : "Marks pay for the rooms"))),
      bar(m.marksWeek / WEEKLY_MARKS, "b", "Given this week"), h("p.small.muted", { style: "margin:6px 0 12px" }, `You gave ${m.marksWeek} of ${WEEKLY_MARKS} this week. You hold ${n(s.marks)}`),
      h("button.main", { disabled: give < 1, onclick: () => doIt(root, app, { a: "donate", marks: give }, `Gave ${n(give)} marks`, redo) }, give > 0 ? `Give ${n(give)} marks` : left <= 0 ? "You have given your share this week" : "Clear stops to earn marks"),
      givers.length > 0 && h("p.small.muted", { style: "margin-top:12px" }, `${n(week)} marks given by ${count(givers.length, "member")} this week. Most: ${givers.slice(0, 3).map((x) => `${x.id === s.id ? "you" : x.name} ${n(x.marksWeek)}`).join(", ")}`)),
    h("h2", null, "What the hall gives you"),
    gets.length ? h("div.panel", null, h("ul.gets", null, gets.map((x) => h("li", null, ic(ROOM_ICON[x.r.id], 22), x.text)), plus > 0 && h("li.total", null, ic("up", 22), `${n(plus)} Power in total`)), t < 1 && h("p.small.muted", { style: "margin-top:10px" }, `You are new, so you get ${Math.round(t * 100)}% of each bonus. All of it in ${count(Math.max(1, days), "day")}`)) : h("p.note", { style: "margin-top:0" }, "Nothing yet. Every room you build helps every member at once."),
    h("h2", null, "Where it counts"),
    h("div.rows.where", null, ([["check", "Lines, single stops, Deep Line, Long Night and raids", "All of it"], ["check", "Bell War", `All of it, up to ${n(BRACKETS[g.war?.bracket ?? guildBracket(g)].top)} Power`], ["close", "Daily Bell and Weekly Line", "Everyone has the same strength there. Your extra experience and materials still arrive"]] as const).map(([i, a, b]) => h("div", null, ic(i, 20), h("div.grow", null, h("h3", null, a), h("p.small.muted", null, b))))),
  ];
}
function week(root: HTMLElement, app: App, g: Guild): (Node | null)[] {
  const day = weekday(app.now()), warOpen = day >= 3 && g.war, r = g.raid;
  return [
    owedPanel(root, app, () => mountGuild(root, app, "week")),
    h("div.rows", null,
      h("button", { onclick: () => app.go("raid") }, h("div.plate", null, ic("boss")), h("div.grow", null, h("h3", null, `Raid, tier ${r?.tier ?? 1}`), h("p.small.muted", null, r?.broken ? "The boss is down" : day <= 2 ? `${Math.ceil((100 * (r?.left ?? 0)) / (r?.pool || 1))}% health left. Ends Wednesday night, UTC` : "Runs Monday to Wednesday"), r && bar(1 - r.left / r.pool, "b", "Damage done")), ic("next", 18)),
      h("button", { onclick: () => (warOpen ? app.go("war") : app.toast(day >= 3 ? "No rival this week. A guild needs three members by Thursday" : "The Bell War opens on Thursday, UTC")) }, h("div.plate", null, ic("swords")), h("div.grow", null, h("h3", null, "Bell War"), h("p.small.muted", null, warOpen ? (() => { const w = warTally(g.war!); return `${w.ours} to ${w.theirs} against ${g.war!.rival.name}${g.war!.rival.bot ? ", run by the game" : ""}`; })() : day >= 3 ? "No rival this week" : "Opens Thursday. Two guilds, nine stops")), ic("next", 18)),
      h("button", { onclick: () => app.go("events") }, h("div.plate", null, ic("clock")), h("div.grow", null, h("h3", null, "All contests"), h("p.small.muted", null, "What is on now, and what you can win")), ic("next", 18))),
    h("h2", null, "Goals for the week"), h("p.note", { style: "margin:0 16px 10px" }, "Each goal pays the hall 120 marks and 15 season points."), h("div.rows", null, g.goals.map((q) => h("div", null, h("div.grow", null, h("h3", null, q.text), h("p.small.muted", null, q.paid ? "Done" : `${n(q.n)} so far`), bar(q.n / q.goal, "b")), q.paid && ic("check")))),
    h("h2", null, "Lately"), g.log.length ? h("ul", { style: "margin:0 16px" }, g.log.slice(0, 8).map((l) => h("li.small", { style: "padding:6px 0;border-bottom:1px solid var(--rule)" }, l.text))) : h("p.note", { style: "margin-top:0" }, "Nothing yet this week."),
  ];
}
function signals(root: HTMLElement, app: App, g: Guild): Node[] {
  return [
    h("h2", { style: "margin-top:6px" }, "Send a signal"), h("div.two", null, SIGNALS.map((x, i) => h("button.side", { style: "border-color:var(--rule)", onclick: () => doIt(root, app, { a: "signal", s: i }, "Sent", () => mountGuild(root, app, "signals")) }, x))),
    h("h2", null, "Recent"), g.signals.length ? h("div.rows", null, g.signals.map((x) => h("div", null, h("div.grow", null, h("h3", null, x.name), h("p.muted", null, SIGNALS[x.s]))))) : h("p.note", { style: "margin-top:0" }, "Quiet so far. Say hello."),
  ];
}

// ------------------------------------------------------------------ joining
export async function mountFindGuild(root: HTMLElement, app: App): Promise<void> {
  const s = app.save, online = app.provider.online, shut = s.lineOpen < GUILD_LINE, pw = power(s, app.hall), list = h("div.rows", null, h("div", null, "Looking for guilds"));
  const name = h("input.field", { id: "guildname", maxlength: 20, placeholder: "Guild name", "aria-label": "Guild name", autocomplete: "off" }) as HTMLInputElement, code = h("input.field", { id: "guildcode", maxlength: 12, placeholder: "Eight letters", "aria-label": "Invite code", autocomplete: "off", autocapitalize: "characters", spellcheck: "false" }) as HTMLInputElement;
  const open = () => app.go("guild"), again = () => void mountFindGuild(root, app);
  screen(root, app, { title: "Join a guild", sub: `Up to ${GUILD_MAX} players share one hall`, tab: "guild" },
    h("div.panel", null, h("ul", null, [["armory", "A shared hall that makes every member stronger"], ["swords", "A Bell War against another guild every week"], ["boss", "Raids and goals you finish together"]].map(([i, t]) => h("li.line", { style: "padding:6px 0" }, ic(i), h("span", null, t)))), h("p.small.muted", { style: "margin-top:8px" }, "No theft and no attacks. Nothing is lost when you are away.")),
    shut && h("p.note", null, `Guilds open when you reach line ${GUILD_LINE}.`),
    online && [h("h2", null, "Have a code?"), h("div.pair", null, code, h("button.side.fix", { disabled: shut, onclick: () => doIt(root, app, { a: "code", code: code.value }, "Welcome in", () => (app.guild ? open() : undefined)) }, "Join"))],
    h("h2", null, "Start your own"), h("div.pair", null, name, h("button.side.fix", { disabled: shut, onclick: () => doIt(root, app, { a: "create", name: name.value }, "Your guild is open", () => (app.guild ? open() : undefined)) }, "Start")), !online && h("p.note", null, "Practice players will join it on this device."),
    h("h2", null, online ? "Open guilds" : "Practice guilds"), !online && h("p.note", { style: "margin:0 16px 10px" }, "These are run by the game, so you can try the hall, raid and war on your own."), list);
  try {
    const gs = await app.provider.guilds(s, app.now());
    list.replaceChildren(...(gs.length ? gs.map((g) => { const asked = g.requests.some((r) => r.id === s.id), weak = pw < g.minPower, ask = g.join === "request"; return h("div", null, banner(g), h("div.grow", null, h("h3", null, g.name), h("p.small.muted", null, `${count(g.members.length, "member")}, hall level ${hallLevel(g)}, ${BRACKETS[guildBracket(g)].name}`), g.motto !== undefined && MOTTOS[g.motto] && h("p.small", null, MOTTOS[g.motto]), weak && h("p.small.bad", null, `Needs ${n(g.minPower)} Power`)), h("button.side", { disabled: shut || weak || asked, "aria-label": `${ask ? "Ask to join" : "Join"} ${g.name}`, onclick: () => doIt(root, app, { a: "join", id: g.id }, `Welcome to ${g.name}`, () => (app.guild ? open() : again())) }, asked ? "Asked" : ask ? "Ask" : "Join")); }) : [h("div", null, "No open guilds yet. Start the first one")]));
  } catch (e) { list.replaceChildren(trouble((e as Error).message, again)); }
}

// ------------------------------------------------------------------ members
type Ask = "" | "remove" | "keeper" | "leave" | "report";
export function mountMembers(root: HTMLElement, app: App, open = "", ask: Ask = ""): void {
  const g = app.guild; if (!g) return void mountFindGuild(root, app);
  const m = me(app)!, list = [...g.members].sort((a, b) => b.power - a.power), lead = canDo(m, "invite"), online = app.provider.online, redo = () => mountMembers(root, app), show = (id: string, a: Ask = "") => mountMembers(root, app, id, a), act = (a: GuildAct, good: string) => doIt(root, app, a, good, redo);
  const tools = (x: Member): HTMLElement => {
    if (ask === "remove") return sure(`Remove ${x.name} from the guild? Marks they gave stay in the hall.`, "Remove", () => act({ a: "remove", id: x.id }, `${x.name} was removed`), () => show(x.id));
    if (ask === "keeper") return sure(`Make ${x.name} the Keeper? You become a Warden, and only they can hand it back.`, "Hand over", () => act({ a: "role", id: x.id, role: "keeper" }, `${x.name} is now Keeper`), () => show(x.id));
    if (ask === "report") return sure(`Report the name ${x.name}? A person will look at it.`, "Report", () => void app.provider.report(x.id, "name").then((why) => { app.toast(why || "Reported. Thank you"); redo(); }), () => show(x.id));
    const can = canDo(m, "remove") && x.role !== "keeper" && !(x.role === "warden" && m.role !== "keeper"), b = (t: string, go: () => void, c = "") => h("button.side", { class: c, onclick: go }, t);
    return h("div.acts", null,
      m.role === "keeper" && b(x.role === "warden" ? "Make Ringer" : "Make Warden", () => act({ a: "role", id: x.id, role: x.role === "warden" ? "ringer" : "warden" }, `${x.name} is now a ${x.role === "warden" ? "Ringer" : "Warden"}`)),
      m.role === "keeper" && !x.bot && b("Make Keeper", () => show(x.id, "keeper")),
      online && !x.bot && b("Report name", () => show(x.id, "report")),
      can && b("Remove", () => show(x.id, "remove"), "danger"));
  };
  const some = (x: Member) => x !== m && (canDo(m, "remove") || (online && !x.bot));
  screen(root, app, { title: "Members", sub: `${g.members.length} of ${GUILD_MAX} in ${g.name}`, back: "guild", tab: "guild", extra: canDo(m, "settings") && h("button.iconbtn", { onclick: () => app.go("guildset"), "aria-label": "Guild settings" }, ic("settings")) },
    lead && g.requests.length > 0 && [h("h2", { style: "margin-top:4px" }, "Asking to join"), h("div.rows.gapafter", null, g.requests.map((x) => h("div.ask", null, h("div.grow", null, h("h3", null, x.name), h("p.small.muted", null, `${n(x.power)} Power${x.id.startsWith("bot-") ? ". Practice player" : ""}`)), h("div.acts", null, h("button.side", { onclick: () => act({ a: "accept", id: x.id }, `${x.name} joined`) }, "Accept"), h("button.side.danger", { onclick: () => act({ a: "decline", id: x.id }, `${x.name} was turned down`) }, "Decline")))))],
    lead && online && g.code && h("div.panel", null, h("div.line", null, h("div.grow", null, h("p.small.muted", null, "Invite code"), h("p.code", null, `${g.code.slice(0, 4)} ${g.code.slice(4)}`)), h("button.side", { onclick: async () => { try { await navigator.clipboard.writeText(g.code!); app.toast("Copied"); } catch { app.toast(`The code is ${g.code}`); } } }, "Copy")), h("p.small.muted", { style: "margin:8px 0" }, "Anyone with this code can join at once, whatever the door and Power limit say."), h("button.text", { onclick: () => act({ a: "newCode" }, "New code made. The old one is dead") }, "Make a new code")),
    lead && !online && h("p.note", { style: "margin:0 16px 12px" }, g.join === "closed" ? "The door is closed, so nobody new will come." : g.join === "request" ? "Practice players ask to join, up to two a day. Invite codes open with online play." : "Practice players join by themselves, up to two a day. Invite codes open with online play."),
    h("div.rows", null, list.map((x, i) => { const on = open === x.id && some(x), body = [h("span.rank", null, i + 1), h("div.grow", null, h("h3", null, x.name), h("p.small.muted", null, `${x.bot ? `Practice ${ROLE[x.role]}` : ROLE[x.role]}${x.title ? `, ${x.title}` : ""}. ${n(x.marksWeek)} marks`)), h("div.right", null, h("div.num", null, n(x.power)), h("div.small.muted", null, "Power"))];
      return some(x) ? h("div.member", { class: on ? "on" : "" }, h("button", { "aria-expanded": on, onclick: () => show(on ? "" : x.id) }, body, h("span.turn", { class: on ? "up" : "" }, ic("next", 16))), on && tools(x)) : h("div", { class: x === m ? "you" : "" }, body); })),
    h("p.note", null, "Marks are what each member gave the hall this week. The Keeper runs the guild. Wardens let people in, remove them and choose rooms."),
    h("div.act", null, ask === "leave" ? sure(`Leave ${g.name}? Marks you gave stay here, and you lose the hall's bonuses.${m.role === "keeper" && g.members.some((x) => x !== m && !x.bot) ? " Another member becomes Keeper." : online || g.practice ? "" : " Your guild closes."}`, "Leave", () => doIt(root, app, { a: "leave" }, "You left the guild", () => app.go("guild")), redo) : h("button.side.danger", { style: "width:100%", onclick: () => show("", "leave") }, "Leave this guild")));
}

// ------------------------------------------------------------------ settings, for the Keeper
interface Draft { name: string; banner: Banner; join: Door; minPower: number; motto: number }
export function mountGuildSet(root: HTMLElement, app: App): void {
  const g = app.guild; if (!g) return void mountFindGuild(root, app);
  if (!canDo(me(app), "settings")) return mountMembers(root, app);
  const d: Draft = { name: g.name, banner: { ...g.banner }, join: g.join, minPower: g.minPower, motto: g.motto ?? -1 }; if (d.banner.ink === d.banner.ground) d.banner.ink = (d.banner.ink + 1) % 6; // what is drawn already
  const was = JSON.stringify(d);
  const view = h("div.preview"), saveB = h("button.main", { onclick: () => void store() }, "Save changes") as HTMLButtonElement, back = () => app.go("members");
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
  const part = (k: keyof Banner, label: string, draw: (i: number) => { el: Node; name: string }) => {
    const row = h("div.picks", { role: "group", "aria-label": label });
    const fill = () => row.replaceChildren(...Array.from({ length: BANNER_PARTS[k] }, (_, i) => { const x = draw(i), same = k === "ink" && i === d.banner.ground; return h("button", { class: d.banner[k] === i ? "sel" : "", "aria-pressed": d.banner[k] === i, "aria-label": x.name, disabled: same, onclick: () => { d.banner[k] = i; if (d.banner.ink === d.banner.ground) d.banner.ink = (i + 1) % 6; fills.forEach((f) => f()); paint(); } }, x.el); }));
    fills.push(fill); return [h("p.small.muted", null, label), row];
  };
  const fills: (() => void)[] = [], swatch = (i: number) => ({ el: h("i.swatch", { style: `background:${COLORS[i]}` }), name: COLOR_NAMES[i] });
  const parts = [part("shape", "Shape", (i) => ({ el: banner({ banner: { ...d.banner, shape: i } }, 38), name: SHAPES[i] })), part("mark", "Symbol", (i) => ({ el: banner({ banner: { ...d.banner, mark: i } }, 38), name: MARKS[i] })), part("ground", "Cloth color", swatch), part("ink", "Symbol color", swatch)];
  const doors = h("div.rows", { role: "radiogroup", "aria-label": "Who can join" }), online = app.provider.online;
  const paintDoors = () => doors.replaceChildren(...([["open", "Open", online ? "Anyone with enough Power joins at once" : "Practice players join by themselves"], ["request", "Ask first", "You or a Warden accept each one"], ["closed", "Closed", online ? "Only people with your invite code" : "Nobody new joins"]] as [Door, string, string][]).map(([id, t, line]) => h("button", { role: "radio", "aria-checked": String(d.join === id), class: d.join === id ? "on" : "", onclick: () => { d.join = id; paintDoors(); paint(); } }, h("div.grow", null, h("h3", null, t), h("p.small.muted", null, line)), h("span.radio", { class: d.join === id ? "sel" : "" }))));
  const least = h("b.num", null, d.minPower ? n(d.minPower) : "None"), power0 = h("input", { type: "range", id: "gpower", min: 0, max: 1500, step: 25, value: d.minPower, oninput: () => { d.minPower = Number(power0.value); least.textContent = d.minPower ? n(d.minPower) : "None"; paint(); } }) as HTMLInputElement;
  screen(root, app, { title: "Guild settings", back: "members", tab: "guild" },
    view, h("h2", { style: "margin-top:14px" }, "Name"), h("div", { style: "margin:0 16px" }, name), h("h2", null, "Motto"), h("div", { style: "margin:0 16px" }, motto),
    h("h2", null, "Banner"), h("div.panel", null, parts), h("h2", null, "Who can join"), doors,
    h("div.panel", { style: "margin-top:10px" }, h("label", { for: "gpower", style: "display:flex;justify-content:space-between;gap:12px" }, h("h3", null, "Least Power to join"), least), power0), h("div.act", null, saveB));
  fills.forEach((f) => f()); paintDoors(); paint();
}

// ------------------------------------------------------------------ Bell War and the raid
export function mountWar(root: HTMLElement, app: App, sel?: number): void {
  const g = app.guild, w = g?.war; if (!g || !w) return mountGuild(root, app, "week");
  const stops = warStops(w.key, w.pair, w.bracket), t = warTally(w), used = w.tries[app.save.id] ?? 0, left = WAR_TRIES - used, at = sel ?? w.target ?? 4, st = stops[at], br = BRACKETS[w.bracket], capped = power(app.save, app.hall) > br.top, now = app.now(), ends = msToNextDay(now) + (6 - weekday(now)) * 864e5;
  const ours = stopTotal(w.ours[at]), theirs = stopTotal(w.theirs[at]), place = (b: string) => BIOMES.find((x) => x.id === b)!.name;
  const go = async () => { const why = await app.provider.act(app.save, { a: "warTry", stop: at }, app.now()); if (why) return app.toast(why); app.play({ mode: "war", war: { stop: st, bracket: w.bracket } }); };
  screen(root, app, { title: "Bell War", sub: `Ends in ${until(ends)}. Most points wins`, back: "guild", tab: "guild" },
    h("div.versus", null, h("div.side1", null, h("div.line", null, banner(g, 40), h("span.tally.gold", null, t.ours)), h("p.small", { style: "margin-top:4px" }, g.name)), h("span.muted", null, "to"), h("div.side2", null, h("div.line", { style: "justify-content:flex-end" }, h("span.tally", null, t.theirs), banner(w.rival, 40)), h("p.small", { style: "margin-top:4px" }, w.rival.name))),
    w.rival.bot && h("p.note", { style: "margin:0 16px 12px" }, "Your rival is a practice guild, run by the game."),
    h("div.war", { role: "group", "aria-label": "Nine stops" }, stops.map((x) => { const own = t.held[x.i]; return h("button", { class: `${own === "ours" ? "us" : own === "theirs" ? "them" : ""} ${x.i === at ? "pick" : ""}`, "aria-pressed": x.i === at, onclick: () => mountWar(root, app, x.i) }, h("div.top2", null, ic(x.spec.job, 22), h("b", null, `${x.points} ${x.points === 1 ? "pt" : "pts"}`)), h("p.small.place", null, place(x.spec.biome).replace(/^The /, "")), h("p.small", { class: own === "ours" ? "gold" : "muted" }, own === "ours" ? "Ours" : own === "theirs" ? "Theirs" : "Open"), w.target === x.i && h("p.small.good", null, "Target")); })),
    h("div.panel", { style: "margin-top:12px" }, h("h2", { style: "margin:0" }, `${place(st.spec.biome)}, ${points(st.points)}`), h("p.muted", null, `${JOBS[st.spec.job].name}. ${JOBS[st.spec.job].brief}`), st.spec.rules.map((r) => h("p.small", null, h("b.gold", null, `${RULES[r].name}. `), RULES[r].brief)),
      h("div.facts", { style: "margin-top:10px" }, h("div", null, h("div.k", null, "Our best three"), h("div.v.num", null, n(ours))), h("div", null, h("div.k", null, "Their best three"), h("div.v.num", null, n(theirs)))), h("p.small", { class: ours > theirs ? "good" : "", style: "margin-top:8px" }, ours > theirs ? `We lead by ${n(ours - theirs)}` : theirs > ours ? `We need ${n(theirs - ours + 1)} more to take it` : ours ? "Tied. One more point takes it" : "First to score holds it"),
      w.ours[at].length > 0 && h("p.small.muted", null, w.ours[at].slice(0, 3).map((x) => `${x.name} ${n(x.score)}`).join(", ")),
      h("button.main", { style: "margin-top:12px", disabled: left <= 0, onclick: go }, left > 0 ? `Play this stop (${left} ${left === 1 ? "try" : "tries"} left)` : "Your three tries are used"), capped && h("p.small.muted", { style: "margin-top:8px" }, `Your Power counts as ${n(br.top)} here, the top of the ${br.name} bracket`)),
    canDo(me(app), "target") && h("div.act", null, h("button.side", { style: "width:100%", onclick: () => doIt(root, app, { a: "target", stop: w.target === at ? null : at }, w.target === at ? "Target cleared" : "Target set for everyone", () => mountWar(root, app, at)) }, w.target === at ? "Clear the target" : "Mark as the guild's target")),
    h("p.note", null, "A stop belongs to the guild with the higher total of its best three scores. Both guilds play exactly the same zones."));
}
/** Uses a raid try and starts the fight. */
export async function fightRaid(app: App): Promise<void> { const g = app.guild!; const why = await app.provider.act(app.save, { a: "raidTry" }, app.now()); if (why) return app.toast(why); app.play({ mode: "raid", raid: { bracket: guildBracket(g), tier: g.raid!.tier } }); }
export function mountRaid(root: HTMLElement, app: App): void {
  const g = app.guild, r = g?.raid; if (!g || !r) return mountGuild(root, app, "week");
  const now = app.now(), open = weekday(now) <= 2 && !r.broken, left = RAID_TRIES - (r.tries[`${app.save.id}|${dayKey(now)}`] ?? 0), bot = new Set(g.members.filter((m) => m.bot).map((m) => m.id));
  screen(root, app, { title: `Raid, tier ${r.tier}`, sub: r.broken ? "The boss is down. A harder one comes on Monday" : open ? `Ends in ${until(msToNextDay(now) + (2 - weekday(now)) * 864e5)}` : "Back on Monday", back: "guild", tab: "guild" },
    owedPanel(root, app, () => mountRaid(root, app)),
    h("div.panel", null, h("div.line", null, ic("boss", 52), h("div.grow", null, h("h3", null, `${n(r.left)} health left`), h("p.small.muted", null, `of ${n(r.pool)}, shared by the whole guild`))), bar(r.left / r.pool, "d", "Boss health"), h("p", { style: "margin:12px 0" }, "Points you score in the fight come off the boss. Going down still counts. If it falls, everyone who fought gets 50 marks."), h("button.main", { disabled: !open || left <= 0, onclick: () => void fightRaid(app) }, r.broken ? "Won this week" : !open ? "Opens Monday" : left > 0 ? `Fight (${left} ${left === 1 ? "try" : "tries"} today)` : "More tries tomorrow")),
    h("h2", null, "Damage"), r.hits.length ? h("div.rows", null, r.hits.slice(0, 30).map((x, i) => h("div", { class: x.member === app.save.id ? "you" : "" }, h("span.rank", null, i + 1), h("div.grow", null, h("h3", null, x.name), bot.has(x.member) && h("p.small.muted", null, "Practice player"), bar(x.score / r.hits[0].score, "b")), h("b.num", null, n(x.score))))) : h("p.note", { style: "margin-top:0" }, "Nobody has fought yet. Go first."));
}
