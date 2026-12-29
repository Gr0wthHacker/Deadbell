/** Looks: what is worn, what the store sells, and the season line. Nothing here changes a number in a fight, on a board or in Power.
 *  Shared by the game and the server, so what is owned and worn is checked in one place. */
import { RINGER_IDS, type RingerId } from "./data";
import { DEEP_MARKS, DEEP_TITLES } from "./deep";
import type { Save } from "./meta";

export type LookKind = "outfit" | "bell" | "tram" | "trail" | "plate" | "decor" | "title" | "pack" | "season" | "gun";
export interface Look {
  id: string; kind: LookKind; name: string; line: string;
  /** Lord gear: glowing runes, a moving cape, an entrance and a finish */ tier?: "lord"; /** the Lord set it belongs to */ set?: string; /** earned by riding, never sold: see EARN */ earn?: string; /** earned the first time this depth of the Deep Line is finished, never sold */ deep?: number;
  /** outfits: who wears it. Without one it fits every Ringer */ ringer?: RingerId; /** outfits: a new color of the usual coat, not a new coat */ dye?: true;
  /** decor: the guild hall room it dresses */ room?: string;
  /** store price in US cents. Without one it comes only from the season line or the supporter pack */ cents?: number;
  /** the main color, for the shelf behind its picture */ tint: string;
}
export const SEASON_ID = "season1", SEASON_NAME = "The Night Market", STEP = 60, STEPS = 30;
const outfit = (ringer: RingerId, id: string, name: string, line: string, tint: string, cents?: number): Look => ({ id: `${ringer}_${id}`, kind: "outfit", ringer, name, line, tint, cents });
const dye = (ringer: RingerId, id: string, name: string, line: string, tint: string): Look => ({ id: `${ringer}_${id}`, kind: "outfit", ringer, dye: true, name, line, tint });
const of = (kind: LookKind) => (id: string, name: string, line: string, tint: string, cents?: number): Look => ({ id: `${kind}_${id}`, kind, name, line, tint, cents });
const bell = of("bell"), tram = of("tram"), trail = of("trail"), plate = of("plate"), title = (id: string, name: string, line: string): Look => ({ id: `title:${id}`, kind: "title", name, line, tint: "#c58330" });
/** The four pieces of a Lord set. earn: what brings it, when it is not sold */
const lord = (id: string, name: string, line: string, tint: string, earn?: string): Look[] => ([["outfit", `lord_${id}`, name, line, 999], ["gun", `gun_${id}`, `${name}'s arms`, "A finish for every gun you carry, runes and all", 399], ["bell", `bell_${id}`, `${name}'s bell`, "Rings in the set's own light", 299], ["tram", `tram_${id}`, `${name}'s car`, "Your tram, dressed for the part", 499]] as const).map(([kind, k, n, l, cents]): Look => ({ id: k, kind, name: n, line: l, tint, tier: "lord", set: id, ...(earn ? { earn } : { cents }) }));
/** How long the Hollow Lord asks for in the Long Night, in seconds: past what a good rider manages, short of the best (par.ts) */
export const NIGHT_GOAL = 720;
/** What earns the Lord sets that are never sold. */
export const EARN: Record<string, { text: string; done: (s: Save) => boolean; /** how far along: done, of */ at?: (s: Save) => [number, number] }> = { line: { text: "Finish line 25", done: (s) => s.lineOpen > 25, at: (s) => [Math.min(25, s.lineOpen - 1), 25] }, night: { text: `Last ${NIGHT_GOAL / 60} minutes in the Long Night`, done: (s) => s.stats.bestNight >= NIGHT_GOAL, at: (s) => [Math.min(NIGHT_GOAL / 60, Math.floor(s.stats.bestNight / 60)), NIGHT_GOAL / 60] } };
/** Hands over the Lord sets a save has earned by now, and says which are new. Called when a ride ends and when a save is read */
export function payEarned(s: Save): string[] { const got: string[] = []; for (const set of LORDS) { const L = LOOKS.filter((l) => l.set === set && l.earn && EARN[l.earn].done(s)), fresh = L.filter((l) => !s.cosmetics.owned.includes(l.id)); if (fresh.length) got.push(set); for (const l of fresh) s.cosmetics.owned.push(l.id); } for (const l of LOOKS) if (l.deep && s.deepest >= l.deep && !s.cosmetics.owned.includes(l.id)) s.cosmetics.owned.push(l.id); return got; }
export const LORDS = ["ember", "tide", "thorn", "storm", "dawn", "hollow"] as const;
/** What a look costs in scrap: 10,000 for Lord gear, 5,000 for the rest. 0: not sold for scrap. The supporter pack, the season line and people are not. */
export const SCRAP_PRICE = { plain: 5000, lord: 10000 };
export const scrapFor = (l: Look): number => (!l.cents || l.kind === "pack" || l.kind === "season" ? 0 : l.tier === "lord" ? SCRAP_PRICE.lord : SCRAP_PRICE.plain);
const DEEP_PLATES: Record<number, [string, string]> = { 5: ["Platform enamel", "#2f6e6a"], 10: ["Depot brass", "#c9a04c"], 20: ["Slate and lamplight", "#333e4a"], 30: ["Off the map", "#0e2038"], 50: ["Bell metal", "#7a4a18"] };
export const LOOKS: Look[] = [
  { id: "supporter", kind: "pack", name: "Supporter pack", line: "Four outfits, a title, a gold name plate and the soundtrack. Once, for good", cents: 499, tint: "#d99a4e" },
  { id: SEASON_ID, kind: "season", name: SEASON_NAME, line: "30 looks to ride for. Yours to finish at any time", cents: 499, tint: "#4fa394" },
  // in the store
  outfit("mara", "harbor", "Harbor watch", "Oilskin coat and storm lamp", "#5b86a8", 299),
  outfit("wren", "frost", "First frost", "White wool and gray fur", "#cfd8dc", 299),
  outfit("odell", "gala", "Closing night", "Tailcoat, a little singed", "#8d4a5b", 399),
  outfit("ash", "forge", "Forge leathers", "Apron, gauntlets and soot", "#a8623a", 199),
  outfit("mara", "band", "Bandmaster", "Red tunic, gold braid and a tall hat", "#b83a2c", 399),
  outfit("wren", "owl", "Night owl", "Feathered hood and round eyes", "#7a6a52", 299),
  outfit("odell", "diver", "Deep diver", "Canvas suit and a copper helmet", "#b87440", 399),
  outfit("ash", "bees", "Beekeeper", "Wide hat, long veil, no bees", "#e0c878", 299),
  bell("ship", "Ship's bell", "Deep tone, blue rings", "#5b86a8", 99), bell("glass", "Glass bell", "High tone, pale rings", "#cfd8dc", 99),
  bell("cow", "Cowbell", "Flat clank, green rings", "#7f9a5a", 99), bell("gong", "Brass gong", "Long low tone, red rings", "#c8923e", 99),
  tram("night", "Night mail", "Dark green with brass trim", "#3f6b56", 199), tram("sea", "Seaside special", "Cream and sky blue", "#8fc0d4", 199),
  { id: "hall_lamps", kind: "decor", room: "armory", name: "Lamplit armory", line: "Rows of warm lamps. The whole guild sees it", cents: 299, tint: "#d9b64e" },
  { id: "hall_ivy", kind: "decor", room: "library", name: "Overgrown library", line: "Ivy on every shelf. The whole guild sees it", cents: 299, tint: "#5f8a52" },
  // Lord sets: four are sold, two are only earned
  ...lord("ember", "Ember Lord", "Black iron, with a forge burning under it", "#ff7a2a"), ...lord("tide", "Tide Lord", "Green bronze from the bottom of the harbor", "#35d0c8"),
  ...lord("thorn", "Thorn Lord", "Bark, bone and a crown that still grows", "#9be04a"), ...lord("storm", "Storm Lord", "Slate plate, and weather to go with it", "#8a7aff"),
  ...lord("dawn", "Dawn Lord", "White and gold, and light through every seam", "#ffd76a", "line"), ...lord("hollow", "Hollow Lord", "Nobody inside. Only the pale fire", "#bfe8ff", "night"),
  // the season line, first row paid, second row free
  outfit("mara", "lantern", "Lantern seller", "Quilted coat, paper lanterns on a pole", "#d8662c"),
  outfit("ash", "eater", "Fire eater", "Bare arms, gold sash, painted face", "#c2413a"),
  outfit("wren", "patch", "Patchwork", "Every pocket from a different coat", "#7a8f5a"),
  dye("mara", "teal", "Mara in teal", "The usual coat, dyed", "#2f8a86"), dye("mara", "plum", "Mara in plum", "The usual coat, dyed", "#75406e"),
  dye("wren", "moss", "Wren in moss", "The usual hood, dyed", "#5f7a3c"), dye("wren", "ink", "Wren in ink", "The usual hood, dyed", "#2c3a5a"),
  dye("odell", "navy", "Odell in navy", "The usual suit, dyed", "#2f4a78"), dye("odell", "ivory", "Odell in ivory", "The usual suit, dyed", "#d8ccb0"),
  dye("ash", "slate", "Ash in slate", "The usual apron, dyed", "#5a6876"), dye("ash", "rose", "Ash in rose", "The usual apron, dyed", "#b85a68"),
  dye("mara", "gold", "Mara in gold", "The usual coat, dyed", "#d0a03a"), dye("ash", "mint", "Ash in mint", "The usual apron, dyed", "#6fae94"),
  bell("lantern", "Paper lantern", "Soft chime, orange rings", "#e08a3c"), bell("cup", "Teacup", "Tiny clink, pink rings", "#d88aa0"), bell("skull", "Sugar skull", "Dry rattle, violet rings", "#8a6ab0"), bell("jar", "Coin jar", "Loose change, gold rings", "#d0a848"),
  tram("market", "Market tram", "Painted stalls down both sides", "#c2603a"), tram("ghost", "The late one", "Bone white, with pale windows", "#c8d4d0"), tram("opera", "Opera car", "Black and gold", "#3a2c28"), tram("rust", "Yard rust", "Never painted, never washed", "#8a5232"),
  trail("ember", "Embers", "Sparks where you step", "#ff8a3a"), trail("moth", "Moths", "Pale wings lift off behind you", "#d8d0b8"), trail("petal", "Petals", "Pink petals fall behind you", "#e08aa0"), trail("chalk", "Chalk", "White prints that fade", "#e8e4d4"), trail("leaf", "Leaves", "Dry leaves turn over as you pass", "#a8702c"),
  plate("gold", "Gold plate", "For the people who kept the lights on", "#d9a441"), plate("lantern", "Lantern plate", "Warm paper light", "#e08a3c"), plate("neon", "Neon plate", "One letter flickers", "#e0508a"), plate("tile", "Station tile", "Straight off the platform wall", "#3a8a8a"), plate("velvet", "Velvet plate", "From the front row", "#7a2440"), plate("star", "Star plate", "A clear night, for once", "#34487a"),
  plate("tin", "Tin plate", "Hammered flat", "#8a9494"), plate("chalk", "Chalkboard", "Written fresh each morning", "#2f4a40"), plate("ivy", "Ivy plate", "It grew there by itself", "#5f8a52"),
  title("keeper", "Lamp Keeper", "In the supporter pack"),
  title("m_haggler", "Haggler", "In the Night Market"), title("m_owl", "Night Owl", "In the Night Market"), title("m_vip", "Best Customer", "In the Night Market"), title("m_eater", "Swallower of Fire", "In the Night Market"), title("m_last", "Last Stall Open", "In the Night Market"),
  // the first time down to a depth: a title and a name plate each
  ...DEEP_MARKS.flatMap((d): Look[] => [{ ...title(DEEP_TITLES[d].id, DEEP_TITLES[d].name, `Finish depth ${d} of the Deep Line`), deep: d }, { ...plate(DEEP_TITLES[d].id, DEEP_PLATES[d][0], `For the ones who came back from depth ${d}`, DEEP_PLATES[d][1]), deep: d }]),
  title("m_window", "Window Shopper", "In the Night Market"), title("m_early", "Early Bird", "In the Night Market"), title("m_regular", "Regular", "In the Night Market"),
];
export const LOOK: Record<string, Look> = Object.fromEntries(LOOKS.map((l) => [l.id, l]));
/** Everything inside the supporter pack. The soundtrack is the music player on the store page. */
export const PACK = ["mara_harbor", "wren_frost", "odell_gala", "ash_forge", "title:keeper", "plate_gold"];
/** The store's shelves, in the order they stand. What is earned stands there too, without a price. */
export const SHELVES: { id: string; name: string; kinds: LookKind[] }[] = [{ id: "outfit", name: "Outfits", kinds: ["outfit"] }, { id: "gun", name: "Guns", kinds: ["gun"] }, { id: "bell", name: "Bells", kinds: ["bell"] }, { id: "tram", name: "Trams", kinds: ["tram"] }, { id: "decor", name: "Guild hall", kinds: ["decor"] }];
export const onShelf = (id: string): Look[] => { const s = SHELVES.find((x) => x.id === id); return s ? LOOKS.filter((l) => (l.cents || l.earn) && s.kinds.includes(l.kind)) : []; };

// ------------------------------------------------------------------ the season line
/** One look on every step for those who bought the line. */
export const PAID: string[] = ["mara_teal", "trail_chalk", "title:m_haggler", "bell_cup", "wren_moss", "plate_tile", "tram_market", "ash_slate", "title:m_owl", "mara_lantern", "trail_moth", "odell_navy", "plate_lantern", "bell_lantern", "wren_ink", "title:m_vip", "tram_ghost", "mara_plum", "plate_velvet", "trail_petal", "odell_ivory", "bell_skull", "title:m_eater", "ash_rose", "plate_star", "tram_opera", "trail_ember", "plate_neon", "title:m_last", "ash_eater"];
/** The free row, by step. */
export const FREE: Record<number, string> = { 1: "title:m_early", 3: "plate_tin", 6: "trail_leaf", 8: "mara_gold", 11: "title:m_window", 13: "bell_jar", 16: "plate_chalk", 19: "tram_rust", 21: "ash_mint", 24: "title:m_regular", 27: "plate_ivy", 30: "wren_patch" };
export interface SeasonState { p: number; /** steps collected in each row */ free: number[]; paid: number[] }
export const seasonOf = (s: Save): SeasonState => s.cosmetics.season ?? { p: 0, free: [], paid: [] };
export const stepAt = (p: number) => Math.min(STEPS, Math.floor(p / STEP));
/** What a ride adds: ten for each cleared stop, twenty for a finished line, five for trying. */
export const ridePoints = (cleared: number, stops: number, won: boolean) => 5 + cleared * 10 + (won && stops > 1 ? 20 : 0);
export function addPoints(s: Save, n: number): number { const q = seasonOf(s), p = Math.min(STEP * STEPS, q.p + Math.max(0, Math.floor(n))); s.cosmetics.season = { ...q, p }; return p - q.p; }
export type Row = "free" | "paid";
export const stepLook = (row: Row, n: number): string => (row === "free" ? FREE[n] ?? "" : PAID[n - 1] ?? "");
/** Steps that can be collected now. */
export function dueSteps(s: Save): { row: Row; n: number }[] {
  const q = seasonOf(s), at = stepAt(q.p), out: { row: Row; n: number }[] = [];
  for (let n = 1; n <= at; n++) { if (FREE[n] && !q.free.includes(n)) out.push({ row: "free", n }); if (owns(s, SEASON_ID) && !q.paid.includes(n)) out.push({ row: "paid", n }); }
  return out;
}
export function collectStep(s: Save, row: Row, n: number): string {
  if (!stepLook(row, n)) return "There is nothing on that step"; if (row === "paid" && !owns(s, SEASON_ID)) return "That row comes with the season line";
  const q = seasonOf(s); if (n > stepAt(q.p)) return "Ride a little further first"; if (q[row].includes(n)) return "You already have it";
  s.cosmetics.season = { ...q, [row]: [...q[row], n].sort((a, b) => a - b) }; give(s, stepLook(row, n)); return "";
}

// ------------------------------------------------------------------ owning and wearing
export function give(s: Save, id: string): void { for (const x of id === "supporter" ? [id, ...PACK] : [id]) if (!s.cosmetics.owned.includes(x)) s.cosmetics.owned.push(x); }
export const owns = (s: Save, id: string): boolean => s.cosmetics.owned.includes(id) || (PACK.includes(id) && s.cosmetics.owned.includes("supporter"));
/** Where a look is worn. Outfits have one place for each Ringer; one that fits everybody goes on the Ringer named after an @, such as lord_ember@wren, or on the one in use. */
export const wornNow = (s: Save, l: Look): boolean => { const c = s.cosmetics; return l.kind === "outfit" ? c.outfit[l.ringer ?? s.ringer] === l.id : l.kind === "title" ? `title:${c.title}` === l.id : l.kind === "decor" ? !!c.decor?.includes(l.id) : l.kind === "bell" ? c.bell === l.id : l.kind === "gun" ? c.gun === l.id : l.kind === "tram" ? c.tram === l.id : l.kind === "trail" ? c.trail === l.id : l.kind === "plate" ? c.plate === l.id : false; };
export function wear(s: Save, id0: string, on: boolean): string {
  const [id, at] = id0.split("@"), l = LOOK[id], c = s.cosmetics; if (!l || l.kind === "pack" || l.kind === "season") return "No such look"; if (!owns(s, id)) return "That isn't yours yet";
  if (l.kind === "outfit") { const o = { ...c.outfit }, r = l.ringer ?? (RINGER_IDS.includes(at as RingerId) ? (at as RingerId) : s.ringer); if (on) o[r] = id; else if (o[r] === id) delete o[r]; c.outfit = o; }
  else if (l.kind === "decor") { const rest = (c.decor ?? []).filter((x) => x !== id && LOOK[x]?.room !== l.room); c.decor = on ? [...rest, id] : rest; }
  else if (l.kind === "title") { if (on) c.title = id.slice(6); else if (wornNow(s, l)) c.title = ""; }
  else if (on) c[l.kind] = id; else if (wornNow(s, l)) c[l.kind] = "";
  return "";
}
/** Drops anything a save wears or holds that does not exist or is not owned. Used when a save is read. */
export function tidyLooks(s: Save): void {
  const c = s.cosmetics, str = (v: unknown) => (typeof v === "string" ? v : ""), good = (v: unknown, k: LookKind) => { const id = str(v); return LOOK[id]?.kind === k && owns(s, id) ? id : ""; };
  c.owned = [...new Set(c.owned.filter((x) => typeof x === "string"))]; c.bell = good(c.bell, "bell"); c.tram = good(c.tram, "tram"); c.gun = good(c.gun, "gun"); c.trail = good(c.trail, "trail"); c.plate = good(c.plate, "plate");
  c.outfit = Object.fromEntries(Object.entries(c.outfit && typeof c.outfit === "object" ? c.outfit : {}).filter(([r, id]) => LOOK[str(id)]?.kind === "outfit" && (LOOK[str(id)].ringer ?? r) === r && owns(s, str(id)))); c.decor = Array.isArray(c.decor) ? c.decor.filter((x) => good(x, "decor")) : [];
  const q = c.season as Partial<SeasonState> | undefined, list = (v: unknown, row: Row, max: number) => (Array.isArray(v) ? [...new Set(v.filter((n) => Number.isInteger(n) && n >= 1 && n <= max && stepLook(row, n)))] : []); const p = typeof q?.p === "number" && isFinite(q.p) ? Math.max(0, Math.min(STEP * STEPS, Math.floor(q.p))) : 0;
  c.season = { p, free: list(q?.free, "free", stepAt(p)), paid: list(q?.paid, "paid", stepAt(p)) };
  c.scrap = Array.isArray(c.scrap) ? [...new Set(c.scrap.filter((x) => !!LOOK[str(x)] && scrapFor(LOOK[str(x)]) > 0 && c.owned.includes(x)))] : [];
  const b = c.spend as { limit?: unknown; list?: unknown } | undefined; c.spend = { limit: b && (b.limit === null || (typeof b.limit === "number" && b.limit >= 0)) ? (b.limit as number | null) : LIMIT, list: Array.isArray(b?.list) ? (b!.list as Bought[]).filter((x) => x && typeof x.id === "string" && x.cents >= 0 && x.at >= 0).slice(-200) : [] };
}

// ------------------------------------------------------------------ paying with scrap. Scrap comes only from riding, so this is open to everyone from the start
/** Why this can't be bought with scrap now, or "". */
export function whyNotScrap(s: Save, id: string): string {
  const l = LOOK[id], k = l ? scrapFor(l) : 0; if (!l) return "No such look"; if (owns(s, id)) return "You already have it"; if (l.earn) return `Earned, not sold. ${EARN[l.earn]?.text ?? ""}`.trim(); if (!k) return "Not sold for scrap";
  return s.scrap < k ? `Needs ${(k - s.scrap).toLocaleString("en-US")} more scrap` : "";
}
/** Takes the scrap and gives the look. Keeps a note of it, so a save moved online can show how it came by its looks. */
export function buyScrap(s: Save, id: string): string { const why = whyNotScrap(s, id); if (why) return why; s.scrap -= scrapFor(LOOK[id]); s.cosmetics.scrap = [...(s.cosmetics.scrap ?? []), id]; give(s, id); return ""; }

// ------------------------------------------------------------------ paying. No payments are connected: this is only what must be true before one is asked for
export interface Bought { id: string; cents: number; at: number }
export interface Spend { /** most a month in cents. null is no limit */ limit: number | null; list: Bought[] }
export const LIMIT = 3000, LIMITS: (number | null)[] = [0, 500, 1000, 3000, null];
export const usd = (cents: number) => `$${(cents / 100).toFixed(2)}`;
export const spendOf = (s: Save): Spend => s.cosmetics.spend ?? { limit: LIMIT, list: [] };
const month = (t: number) => new Date(t).toISOString().slice(0, 7);
export const spentThisMonth = (s: Save, now: number) => spendOf(s).list.filter((b) => month(b.at) === month(now)).reduce((a, b) => a + b.cents, 0);
/** Why this can't be bought now, or "". */
export function whyNot(s: Save, id: string, now: number): string {
  const l = LOOK[id], q = spendOf(s); if (!l?.cents) return "That isn't sold"; if (owns(s, id)) return "You already have it";
  if (id === "supporter" && PACK.filter((x) => LOOK[x].kind === "outfit").every((x) => owns(s, x))) return "You already have every outfit in it";
  if (q.limit !== null && spentThisMonth(s, now) + l.cents > q.limit) return q.limit ? `That would pass your limit of ${usd(q.limit)} a month` : "Buying is switched off in Settings"; return "";
}
/** The most to spend in a month. */
export function setLimit(s: Save, v: number | null): string { if (!LIMITS.includes(v)) return "No such limit"; s.cosmetics.spend = { ...spendOf(s), limit: v }; return ""; }
/** Writes down a finished purchase and hands it over. Called by the store connection alone. */
export function bought(s: Save, id: string, now: number): void { const l = LOOK[id]; if (!l?.cents) return; const q = spendOf(s); s.cosmetics.spend = { ...q, list: [...q.list, { id, cents: l.cents, at: now }].slice(-200) }; give(s, id); }
