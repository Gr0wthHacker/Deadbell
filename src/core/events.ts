/** What is running now, how long it lasts and what it pays. Prizes are marks, titles and looks. They never include gear or strength. */
import type { Save } from "./meta";
import { BRACKETS, guildBracket, RAID_PAY, RAID_TRIES, seasonAt, SEASON_PAY, warTally, WAR_PAY, WAR_TRIES, type Guild } from "./guild";
import { PAGES } from "./book";
import { LANDMARKS } from "./landmarks";
import { LOOKS } from "./looks";
import { dayKey, msToNextDay, weekday } from "./route";

export const TITLES: Record<string, { name: string; how: string; look?: boolean }> = {
  daily: { name: "Full Pealer", how: "Beat the top target on a Daily Bell" },
  weekly: { name: "Line Keeper", how: "Beat the top target on a Weekly Line" },
  night: { name: "Night Watch", how: "Beat the top target in a Long Night" },
  war: { name: "War Ringer", how: "Play in a Bell War your guild wins" },
  raid: { name: "Raid Hand", how: "Help bring down a raid of tier 3 or higher" },
  podium: { name: "High Ringer", how: "Finish a guild season in the top three" },
  winner: { name: "Season Bell", how: "Win a guild season" },
  ...Object.fromEntries(PAGES.map((p) => [p.title, { name: p.titleName, how: `Every stamp on the ${p.name} page of the field book` }])),
  ...Object.fromEntries(LANDMARKS.map((l) => [l.title, { name: l.titleName, how: `Finish ${l.name.replace("The", "the")}` }])),
  ...Object.fromEntries(LOOKS.filter((l) => l.kind === "title").map((l) => [l.id.slice(6), { name: l.name, how: l.line, look: true }])), // shown on the profile only once they are owned
};
export const hasTitle = (s: Save, id: string) => s.cosmetics.owned.includes(`title:${id}`);
/** The title a player shows, or "". */
export const titleOf = (s: Save): string => (hasTitle(s, s.cosmetics.title) ? TITLES[s.cosmetics.title]?.name ?? "" : "");
function giveTitle(s: Save, id: string): boolean {
  if (!TITLES[id] || hasTitle(s, id)) return false;
  s.cosmetics.owned.push(`title:${id}`); if (!s.cosmetics.title) s.cosmetics.title = id;
  return true;
}

export type SoloEvent = "daily" | "weekly" | "night";
export const isSolo = (b: string): b is SoloEvent => b === "daily" || b === "weekly" || b === "night";
/** Marks for beating the low, middle and top target. A better try later pays the difference. */
const PAY: Record<SoloEvent, [number, number, number]> = { daily: [15, 25, 40], weekly: [30, 50, 80], night: [20, 35, 60] };
export interface Prize { marks: number; titles: string[]; why: string[] }
/** Targets from low to high, with what each pays in total. pars come from boards.ts, highest first. */
export function prizeSteps(b: SoloEvent, pars: { value: number }[]): { target: number; marks: number; title: string }[] {
  return [...pars].sort((x, y) => x.value - y.value).slice(0, 3).map((p, i) => ({ target: p.value, marks: PAY[b][i], title: i === 2 ? b : "" }));
}
const reached = (b: SoloEvent, v: number | null, pars: { value: number }[]) => (v === null ? -1 : prizeSteps(b, pars).filter((s) => v >= s.target).length - 1);
/** Pays a solo event into the save. old is the best before this run. Null when nothing new was won. */
export function award(s: Save, b: SoloEvent, value: number, old: number | null, pars: { value: number }[]): Prize | null {
  const steps = prizeSteps(b, pars), now = reached(b, value, pars), was = reached(b, old, pars);
  if (now <= was) return null;
  const marks = steps[now].marks - (was >= 0 ? steps[was].marks : 0), titles = steps[now].title && giveTitle(s, steps[now].title) ? [steps[now].title] : [];
  s.marks += marks;
  return { marks, titles, why: [now === 2 ? "Top target beaten" : now === 1 ? "Second target beaten" : "First target beaten"] };
}
/** Pays what the guild owes a member. */
export function collect(s: Save, o: { marks: number; titles: string[] }): void { s.marks += o.marks; for (const t of o.titles) giveTitle(s, t); }

// ------------------------------------------------------------------ the list
export type EventId = SoloEvent | "war" | "raid" | "season";
export interface GameEvent {
  id: EventId; name: string; icon: string; what: string;
  /** whether it can be played now */ open: boolean;
  /** ms until it ends, or until it opens when it is shut */ ms: number;
  /** tries left, or null for no limit */ left: number | null;
  /** what it is ranked by */ kit: "Same kit for everyone" | "Your gear counts";
  prizes: { need: string; marks: number; title: string }[]; state: string;
}
/** Every contest, open ones first. tries: ranked tries left on the solo ones. show turns a score into words. */
export function eventsNow(now: number, g: Guild | null, me: string, tries: { daily: number | null; weekly: number | null }, pars: Record<SoloEvent, { value: number }[]>, show: (b: SoloEvent, v: number) => string): GameEvent[] {
  const day = weekday(now), tonight = msToNextDay(now), monday = tonight + (6 - day) * 864e5, to = (d: number) => tonight + ((d - 1 - day + 7) % 7) * 864e5, s = seasonAt(now);
  const solo = (b: SoloEvent, name: string, icon: string, what: string, ms: number, left: number | null, kit: GameEvent["kit"]): GameEvent => ({ id: b, name, icon, what, open: true, ms, left, kit, state: "", prizes: prizeSteps(b, pars[b]).map((p) => ({ need: b === "night" ? `Last ${show(b, p.target)}` : `Score ${show(b, p.target)}`, marks: p.marks, title: p.title })) });
  const w = g?.war && !g.war.closed ? g.war : null, r = g?.raid ?? null, warDays = day >= 3, raidDays = day <= 2, t = w ? warTally(w) : null;
  const list: GameEvent[] = [
    solo("daily", "Daily Bell", "bell", "One zone, the same for every player today", tonight, tries.daily, "Same kit for everyone"),
    solo("weekly", "Weekly Line", "flag", "Three zones and a boss. Your best of three tries counts", monday, tries.weekly, "Same kit for everyone"),
    solo("night", "Long Night", "endless", "One endless zone. Last as long as you can", monday, null, "Your gear counts"),
    { id: "war", name: "Bell War", icon: "swords", what: "Two guilds fight over nine stops", open: warDays && !!w, ms: warDays ? monday : to(3), left: w ? Math.max(0, WAR_TRIES - (w.tries[me] ?? 0)) : null, kit: "Your gear counts",
      state: w && t ? `${t.ours} to ${t.theirs} against ${w.rival.name}` : warDays && g ? "No rival this week. A guild needs three members by Thursday" : "",
      prizes: [{ need: "Win, having played", marks: WAR_PAY.win, title: "war" }, { need: "Draw", marks: WAR_PAY.draw, title: "" }, { need: "Lose, having played", marks: WAR_PAY.loss, title: "" }] },
    { id: "raid", name: "Guild raid", icon: "boss", what: "One boss with health shared by the whole guild", open: raidDays && !!r && !r.broken, ms: raidDays && !r?.broken ? to(3) : monday, left: r ? Math.max(0, RAID_TRIES - (r.tries[`${me}|${dayKey(now)}`] ?? 0)) : null, kit: "Your gear counts",
      state: r ? (r.broken ? `Tier ${r.tier} is down` : `Tier ${r.tier}, ${Math.ceil((100 * r.left) / r.pool)}% health left`) : "", prizes: [{ need: "Bring it down, having fought", marks: RAID_PAY, title: (r?.tier ?? 1) >= 3 ? "raid" : "" }] },
    { id: "season", name: "Season ladder", icon: "trophy", what: "Points from wars, raids and weekly goals over six weeks", open: true, ms: s.ends - now, left: null, kit: "Your gear counts",
      state: g ? `Week ${s.week + 1} of 6. ${g.seasonPoints.toLocaleString("en-US")} points in ${BRACKETS[guildBracket(g)].name}` : `Week ${s.week + 1} of 6`, prizes: [{ need: "First place", marks: SEASON_PAY[0], title: "winner" }, { need: "Second place", marks: SEASON_PAY[1], title: "podium" }, { need: "Third place", marks: SEASON_PAY[2], title: "podium" }, { need: "Fourth to tenth", marks: SEASON_PAY[3], title: "" }] },
  ];
  return [...list.filter((e) => e.open), ...list.filter((e) => !e.open)];
}
