import { BIOMES, JOBS, RULES } from "../../core/data";
import { BRACKETS, canDo, CATCH_UP_LEVELS, guildBracket, guildPower, GUILD_MAX, hallLevel, ROOM_MAX, roomCost, ROOMS, SIGNALS, stopTotal, tenure, voteTally, WAR_TRIES, warStops, warTally, WEEKLY_MARKS, RAID_TRIES, type Guild, type RoomId } from "../../core/guild";
import { BOARDS, type BoardId, type GuildAct } from "../../core/boards";
import { power } from "../../core/meta";
import { dayKey, msToNextDay, weekday } from "../../core/route";
import type { App } from "./app";
import { bar, h, ic, n, screen, ticks, until } from "./dom";

const ROOM_ICON: Record<RoomId, string> = { armory: "armory", infirmary: "infirmary", belltower: "belltower", foundry: "hallfoundry", library: "library", kitchen: "kitchen", maproom: "maproom", trophies: "trophies" };
const COLORS = ["#d99a4e", "#4fa394", "#e0573f", "#cfd8dc", "#7f93a8", "#a8c94a"];
/** A guild's banner, drawn from set shapes and colors. */
export function banner(g: { banner: Guild["banner"] }, size = 44): HTMLElement {
  const b = g.banner, ground = COLORS[b.ground], ink = COLORS[(b.ink === b.ground ? b.ink + 1 : b.ink) % 6], cuts = ["M4 2h24v26l-12 6-12-6z", "M4 2h24v32l-12-8-12 8z", "M4 2h24v30H4z", "M4 2h24v22c0 6-6 10-12 12C10 34 4 30 4 24z", "M4 2h24v32l-6-5-6 5-6-5-6 5z", "M4 2h24L16 36z"];
  const marks = ["M10 20c2-2 1-5 2-8a4 4 0 0 1 8 0c1 3 0 6 2 8z", "M16 7l3 7h7l-6 4 2 7-6-4-6 4 2-7-6-4h7z", "M8 10h16v4H8zM8 18h16v4H8z", "M16 8l8 8-8 8-8-8z", "M16 8a8 8 0 1 0 0 16 8 8 0 0 0 0-16zm0 5a3 3 0 1 1 0 6 3 3 0 0 1 0-6z", "M14 7h4v7h7v4h-7v7h-4v-7H7v-4h7z", "M9 23 16 8l7 15h-4l-3-7-3 7z", "M8 9h6v6H8zM18 9h6v6h-6zM8 18h6v6H8zM18 18h6v6h-6z"];
  const t = h("span", { style: "display:inline-flex;flex:none", "aria-hidden": "true" });
  t.innerHTML = `<svg viewBox="0 0 32 38" width="${Math.round(size * 0.84)}" height="${size}"><path d="${cuts[b.shape]}" fill="${ground}"/><path d="${marks[b.mark]}" fill="${ink}" stroke="#0e1718" stroke-width="1"/></svg>`;
  return t;
}
async function doIt(app: App, a: GuildAct, good: string, redo: () => void) { const why = await app.provider.act(app.save, a, app.now()); app.toast(why || good); if (!why) { app.persist(); await app.reload(); } redo(); }
const me = (app: App) => app.guild?.members.find((m) => m.id === app.save.id);

export function mountGuild(root: HTMLElement, app: App, tab: "hall" | "week" | "signals" = "hall"): void {
  const g = app.guild;
  if (!g) return void mountFindGuild(root, app);
  const m = me(app)!, now = app.now(), day = weekday(now), redo = () => mountGuild(root, app, tab), lead = canDo(m, "upgrade"), tally = voteTally(g), total = hallLevel(g), t = tenure(m.joined, now), left = WEEKLY_MARKS - m.marksWeek, give = Math.min(left, app.save.marks), warOpen = day >= 3 && g.war;
  const body = tab === "hall" ? [
    h("div.panel", null, h("div", { style: "display:flex;gap:12px;align-items:center" }, ic("marks", 34), h("div.grow", null, h("h3", null, `${n(g.fund)} marks in the hall`), h("p.small.muted", null, total < CATCH_UP_LEVELS ? "Marks count double until the rooms total 40 levels" : "Marks pay for the rooms below"))), bar(m.marksWeek / WEEKLY_MARKS, "b", "Given this week"), h("p.small.muted", { style: "margin:6px 0 12px" }, `You gave ${m.marksWeek} of ${WEEKLY_MARKS} this week. You hold ${n(app.save.marks)}`),
      h("button.main", { disabled: give < 1, onclick: () => doIt(app, { a: "donate", marks: give }, `Gave ${give} marks`, redo) }, give > 0 ? `Give ${give} marks` : left <= 0 ? "You have given your share this week" : "Clear stops to earn marks")),
    h("h2", null, "Rooms"),
    h("p.note", { style: "margin:0 16px 10px" }, t < 1 ? `You get ${Math.round(t * 100)}% of these bonuses now, and all of them after three days here.` : lead ? "Every member gets every bonus. You choose what to raise next." : "Every member gets every bonus. Vote for the next room."),
    h("div.rows", null, ROOMS.map((r) => {
      const lv = g.rooms[r.id], cost = roomCost(lv + 1), full = lv >= ROOM_MAX, mine = g.votes[app.save.id] === r.id;
      return h("div", { style: "align-items:flex-start" }, h("div.plate", null, ic(ROOM_ICON[r.id])), h("div.grow", null, h("h3", null, r.name), h("p.small", { class: lv ? "good" : "muted" }, lv ? r.at(lv) : r.does), ticks(lv, ROOM_MAX), h("p.small.muted", { style: "margin-top:6px" }, full ? "Complete" : `Level ${lv}. Next costs ${n(cost)} marks${tally[r.id] ? `. ${tally[r.id]} ${tally[r.id] === 1 ? "vote" : "votes"}` : ""}`)),
        full ? null : lead ? h("button.side", { disabled: g.fund < cost, "aria-label": `Raise ${r.name}`, onclick: () => doIt(app, { a: "upgrade", room: r.id }, `${r.name} is level ${lv + 1}`, redo) }, "Raise") : h("button.side", { "aria-pressed": mine, "aria-label": `Vote for ${r.name}`, onclick: () => doIt(app, { a: "vote", room: r.id }, `You voted for the ${r.name}`, redo) }, mine ? "Voted" : "Vote"));
    })),
  ] : tab === "week" ? [
    h("div.rows", null,
      h("button", { onclick: () => app.go("raid") }, h("div.plate", null, ic("boss")), h("div.grow", null, h("h3", null, `Raid, tier ${g.raid?.tier ?? 1}`), h("p.small.muted", null, g.raid?.broken ? "Won. Everyone who joined gets a boss core" : day <= 2 ? `${Math.round((100 * (g.raid?.left ?? 0)) / (g.raid?.pool || 1))}% health left. Ends Wednesday` : "Runs Monday to Wednesday"), g.raid && bar(1 - g.raid.left / g.raid.pool, "b", "Damage done")), ic("next", 18)),
      h("button", { onclick: () => (warOpen ? app.go("war") : app.toast("The Bell War opens on Thursday, UTC")) }, h("div.plate", null, ic("flag")), h("div.grow", null, h("h3", null, "Bell War"), h("p.small.muted", null, warOpen ? (() => { const w = warTally(g.war!); return `Against ${g.war!.rival.name}. ${w.ours} to ${w.theirs}`; })() : "Opens Thursday. Two guilds, nine stops")), ic("next", 18))),
    h("h2", null, "Goals for the week"), h("div.rows", null, g.goals.map((q) => h("div", null, h("div.grow", null, h("h3", null, q.text), h("p.small.muted", null, q.paid ? "Done. The hall was paid 120 marks" : `${n(q.n)} so far`), bar(q.n / q.goal, "b")), q.paid && ic("check")))),
    h("h2", null, "Lately"), g.log.length ? h("ul", { style: "margin:0 16px" }, g.log.slice(0, 8).map((l) => h("li.small", { style: "padding:6px 0;border-bottom:1px solid var(--rule)" }, l.text))) : h("p.note", { style: "margin-top:0" }, "Nothing yet this week."),
  ] : [
    h("h2", { style: "margin-top:6px" }, "Send a signal"), h("div", { style: "display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:0 16px" }, SIGNALS.map((x, i) => h("button.side", { style: "border-color:var(--rule);font-size:15px", onclick: () => doIt(app, { a: "signal", s: i }, "Sent", redo) }, x))),
    h("h2", null, "Recent"), g.signals.length ? h("div.rows", null, g.signals.map((x) => h("div", null, h("div.grow", null, h("h3", null, x.name), h("p.muted", null, SIGNALS[x.s]))))) : h("p.note", { style: "margin-top:0" }, "Quiet so far. Say hello."),
  ];
  screen(root, app, { title: g.name, sub: `${BRACKETS[guildBracket(g)].name} bracket, ${n(guildPower(g))} average Power${g.practice ? ". Members are bots" : ""}`, tab: "guild", extra: h("button.iconbtn", { onclick: () => app.go("members"), "aria-label": "Members", style: "width:auto;padding:0 12px;gap:6px" }, ic("person", 20), `${g.members.length}/${GUILD_MAX}`) },
    h("div.tabs", { role: "tablist" }, ([["hall", "Hall"], ["week", "This week"], ["signals", "Signals"]] as const).map(([id, name]) => h("button", { role: "tab", "aria-selected": tab === id, class: tab === id ? "sel" : "", onclick: () => mountGuild(root, app, id) }, name))), body);
}

export async function mountFindGuild(root: HTMLElement, app: App): Promise<void> {
  const s = app.save, name = h("input.field", { id: "guildname", maxlength: 20, placeholder: "Guild name", "aria-label": "Guild name" }) as HTMLInputElement, list = h("div.rows", null, h("div", null, "Looking for guilds"));
  screen(root, app, { title: "Join a guild", sub: "Up to 30 players share one hall", tab: "guild" },
    h("div.panel", null, h("ul", null, [["armory", "A shared hall that makes every member stronger"], ["flag", "A Bell War against another guild every week"], ["boss", "Raids and goals you finish together"]].map(([i, t]) => h("li", { style: "display:flex;gap:12px;align-items:center;padding:6px 0" }, ic(i), t))), h("p.small.muted", { style: "margin-top:8px" }, "No theft and no attacks. Nothing is lost when you are away.")),
    h("h2", null, "Start your own"), h("div.pair", null, name, h("button.side", { style: "flex:0 0 110px", onclick: () => doIt(app, { a: "create", name: name.value }, "Your guild is open", () => app.go("guild")) }, "Start")),
    h("h2", null, app.provider.online ? "Open guilds" : "Practice guilds"), !app.provider.online && h("p.note", { style: "margin:0 16px 10px" }, "Members of these guilds are bots, so you can try the hall, raid and war offline."), list);
  const gs = await app.provider.guilds(s, app.now());
  list.replaceChildren(...(gs.length ? gs.map((g) => h("div", null, banner(g), h("div.grow", null, h("h3", null, g.name), h("p.small.muted", null, `${g.members.length} members, hall level ${hallLevel(g)}, ${BRACKETS[guildBracket(g)].name}`)), h("button.side", { onclick: () => doIt(app, { a: "join", id: g.id }, g.join === "request" ? "Request sent" : `Welcome to ${g.name}`, () => app.go("guild")) }, g.join === "request" ? "Ask" : "Join"))) : [h("div", null, "No open guilds yet. Start the first one")]));
}

export function mountMembers(root: HTMLElement, app: App): void {
  const g = app.guild; if (!g) return void mountFindGuild(root, app);
  const m = me(app)!, role = { keeper: "Keeper", warden: "Warden", ringer: "Ringer" }, list = [...g.members].sort((a, b) => b.power - a.power);
  screen(root, app, { title: "Members", sub: g.name, back: "guild", tab: "guild" },
    h("div.rows", null, list.map((x, i) => h("div", { class: x === m ? "you" : "" }, h("span.rank", null, i + 1), h("div.grow", null, h("h3", null, x.name), h("p.small.muted", null, `${role[x.role]}${x.bot ? ", bot" : ""}. Gave ${x.marksWeek} marks this week`)), h("div.right", null, h("div.num", null, n(x.power)), h("div.small.muted", null, "Power")), m.role === "keeper" && x !== m && !x.bot && h("button.side", { onclick: () => doIt(app, { a: "role", id: x.id, role: x.role === "warden" ? "ringer" : "warden" }, "Role changed", () => mountMembers(root, app)) }, x.role === "warden" ? "Make Ringer" : "Make Warden")))),
    h("p.note", null, "The Keeper runs the guild. Wardens invite, remove and choose rooms."),
    h("div.act", null, leaveButton(root, app)));
}
function leaveButton(root: HTMLElement, app: App): HTMLElement {
  let sure = false;
  const b = h("button.side.danger", { style: "width:100%", onclick: () => { if (!sure) { sure = true; b.textContent = "Tap again to leave. Marks you gave stay here"; return; } void doIt(app, { a: "leave" }, "You left the guild", () => app.go("guild")); } }, "Leave this guild");
  return b;
}

export function mountWar(root: HTMLElement, app: App, sel?: number): void {
  const g = app.guild, w = g?.war; if (!g || !w) return mountGuild(root, app, "week");
  const stops = warStops(w.key, w.pair, w.bracket), t = warTally(w), used = w.tries[app.save.id] ?? 0, left = WAR_TRIES - used, at = sel ?? w.target ?? 4, st = stops[at], br = BRACKETS[w.bracket], capped = power(app.save, app.hall) > br.top, now = app.now(), ends = msToNextDay(now) + (6 - weekday(now)) * 864e5;
  const ours = stopTotal(w.ours[at]), theirs = stopTotal(w.theirs[at]);
  const go = async () => { const why = await app.provider.act(app.save, { a: "warTry", stop: at }, app.now()); if (why) return app.toast(why); app.play({ mode: "war", war: { stop: st, bracket: w.bracket } }); };
  screen(root, app, { title: "Bell War", sub: `Ends in ${until(ends)}. Most points wins`, back: "guild", tab: "guild" },
    h("div.versus", null, h("div.side1", null, h("div", { style: "display:flex;gap:8px;align-items:center" }, banner(g, 40), h("span.tally.gold", null, t.ours)), h("p.small", { style: "margin-top:4px" }, g.name)), h("span.muted", null, "to"), h("div.side2", null, h("div", { style: "display:flex;gap:8px;align-items:center;justify-content:flex-end" }, h("span.tally", null, t.theirs), banner(w.rival, 40)), h("p.small", { style: "margin-top:4px" }, w.rival.name))),
    h("div.war", { role: "group", "aria-label": "Nine stops" }, stops.map((x) => { const own = t.held[x.i]; return h("button", { class: `${own === "ours" ? "us" : own === "theirs" ? "them" : ""} ${x.i === at ? "pick" : ""}`, "aria-pressed": x.i === at, onclick: () => mountWar(root, app, x.i) }, h("div", { style: "display:flex;justify-content:space-between;align-items:center" }, ic(x.spec.job, 22), h("b", null, `${x.points} ${x.points === 1 ? "pt" : "pts"}`)), h("p.small", { style: "margin-top:4px;font-weight:600" }, BIOMES.find((b) => b.id === x.spec.biome)!.name.replace(/^The /, "")), h("p.small", { class: own === "ours" ? "gold" : "muted" }, own === "ours" ? "We hold it" : own === "theirs" ? "They hold it" : w.target === x.i ? "Target" : "Open")); })),
    h("div.panel", { style: "margin-top:12px" }, h("h2", { style: "margin:0" }, `${BIOMES.find((b) => b.id === st.spec.biome)!.name}, ${st.points} ${st.points === 1 ? "point" : "points"}`), h("p.muted", null, `${JOBS[st.spec.job].name}. ${JOBS[st.spec.job].brief}`), st.spec.rules.map((r) => h("p.small", null, h("b.gold", null, `${RULES[r].name}. `), RULES[r].brief)),
      h("div.facts", { style: "margin-top:10px" }, h("div", null, h("div.k", null, "Our best three"), h("div.v.num", null, n(ours))), h("div", null, h("div.k", null, "Their best three"), h("div.v.num", null, n(theirs)))), h("p.small", { class: ours > theirs ? "good" : "", style: "margin-top:8px" }, ours > theirs ? `We lead by ${n(ours - theirs)}` : theirs > ours ? `We need ${n(theirs - ours + 1)} more to take it` : "First to score holds it"),
      w.ours[at].length > 0 && h("p.small.muted", null, w.ours[at].slice(0, 3).map((x) => `${x.name} ${n(x.score)}`).join(", ")),
      h("button.main", { style: "margin-top:12px", disabled: left <= 0, onclick: go }, left > 0 ? `Play this stop (${left} ${left === 1 ? "try" : "tries"} left)` : "Your three tries are used"), capped && h("p.small.muted", { style: "margin-top:8px" }, `Your Power counts as ${n(br.top)} here, the top of the ${br.name} bracket`)),
    canDo(me(app), "target") && h("div.act", null, h("button.side", { style: "width:100%", onclick: () => doIt(app, { a: "target", stop: w.target === at ? null : at }, w.target === at ? "Target cleared" : "Target set for everyone", () => mountWar(root, app, at)) }, w.target === at ? "Clear the target" : "Mark as the guild's target")),
    h("p.note", null, "A stop belongs to the guild with the higher total of its best three scores. Both guilds play exactly the same zones."));
}

export function mountRaid(root: HTMLElement, app: App): void {
  const g = app.guild, r = g?.raid; if (!g || !r) return mountGuild(root, app, "week");
  const now = app.now(), open = weekday(now) <= 2 && !r.broken, left = RAID_TRIES - (r.tries[`${app.save.id}|${dayKey(now)}`] ?? 0);
  const go = async () => { const why = await app.provider.act(app.save, { a: "raidTry" }, app.now()); if (why) return app.toast(why); app.play({ mode: "raid", raid: { bracket: guildBracket(g), tier: r.tier } }); };
  screen(root, app, { title: `Raid, tier ${r.tier}`, sub: r.broken ? "The boss is down" : open ? `Ends in ${until(msToNextDay(now) + (2 - weekday(now)) * 864e5)}` : "Back on Monday", back: "guild", tab: "guild" },
    h("div.panel", null, h("div", { style: "display:flex;gap:14px;align-items:center" }, ic("boss", 52), h("div.grow", null, h("h3", null, `${n(r.left)} health left`), h("p.small.muted", null, `of ${n(r.pool)}, shared by the whole guild`))), bar(r.left / r.pool, "d", "Boss health"), h("p", { style: "margin:12px 0" }, "Points you score in the fight come off the boss. Going down still counts."), h("button.main", { disabled: !open || left <= 0, onclick: go }, r.broken ? "Won this week" : !open ? "Opens Monday" : left > 0 ? `Fight (${left} ${left === 1 ? "try" : "tries"} today)` : "More tries tomorrow")),
    h("h2", null, "Damage"), r.hits.length ? h("div.rows", null, r.hits.slice(0, 30).map((x, i) => h("div", { class: x.member === app.save.id ? "you" : "" }, h("span.rank", null, i + 1), h("div.grow", null, h("h3", null, x.name), bar(x.score / r.hits[0].score, "b")), h("b.num", null, n(x.score))))) : h("p.note", { style: "margin-top:0" }, "Nobody has fought yet. Go first."));
}

// ------------------------------------------------------------------ leaderboards
export async function mountBoards(root: HTMLElement, app: App, id: BoardId = "daily"): Promise<void> {
  const d = BOARDS.find((b) => b.id === id)!, group = d.kind, now = app.now(), list = h("div.rows", null, h("div", null, "Loading scores")), foot = h("p.note"), mine = h("div");
  const groups = [["equal", "Same kit"], ["power", "Your gear"], ["guild", "Guilds"]] as const;
  const start = () => (id === "daily" || id === "hush" ? app.provider.triesLeft("daily", app.save, now).then((l) => app.play({ mode: "daily" }, l === 0)) : id === "weekly" ? app.provider.triesLeft("weekly", app.save, now).then((l) => app.play({ mode: "weekly" }, l === 0)) : id === "night" ? app.play({ mode: "night" }) : id === "deep" ? app.go("lines") : app.go("guild"));
  screen(root, app, { title: "Boards", sub: group === "equal" ? "Only skill counts here" : group === "power" ? "You are ranked with players of similar Power" : "Guilds of similar Power", tab: "boards" },
    h("div.tabs", { role: "tablist" }, groups.map(([k, name]) => h("button", { role: "tab", "aria-selected": group === k, class: group === k ? "sel" : "", onclick: () => mountBoards(root, app, BOARDS.find((b) => b.kind === k)!.id) }, name))),
    h("div.pair", { style: "margin-bottom:12px" }, BOARDS.filter((b) => b.kind === group).map((b) => h("button.side", { "aria-pressed": b.id === id, style: b.id === id ? "background:var(--raised);border-color:var(--bronze)" : "border-color:var(--rule)", onclick: () => mountBoards(root, app, b.id) }, b.name))),
    h("div.panel", null, h("p", null, d.line), h("p.small.muted", null, `Ranked by ${d.by.toLowerCase()}. ${d.tries}`), mine, group !== "guild" && h("button.main", { style: "margin-top:12px", onclick: start }, id === "deep" ? "Go to the Deep Line" : `Play the ${id === "hush" ? "Daily Bell" : d.name}`)), list, foot);
  const v = await app.provider.board(id, app.save, now);
  if (v.left !== null) mine.replaceChildren(h("p.small.gold", { style: "margin-top:6px" }, v.left > 0 ? `${v.left} ranked ${v.left === 1 ? "try" : "tries"} left` : "Ranked tries used. You can still practice"));
  list.replaceChildren(...(v.rows.length ? v.rows.map((r) => h("div", { class: r.you ? "you" : "" }, h("span.rank", null, r.par ? "" : r.rank), h("div.grow", null, h("h3", { class: r.par ? "muted" : "" }, r.name), r.you ? h("p.small.muted", null, group === "guild" ? "Your guild" : "You") : r.par ? h("p.small.muted", null, "A target to beat") : r.bot && h("p.small.muted", null, "Practice guild, run by bots")), h("b.num", { class: r.par ? "muted" : "" }, r.show))) : [h("div", null, "No scores yet. Yours could be the first")]));
  foot.textContent = v.note + (v.note ? ". " : "") + (v.bracket ? `Your bracket is ${BRACKETS[v.bracket].name}.` : "");
}
