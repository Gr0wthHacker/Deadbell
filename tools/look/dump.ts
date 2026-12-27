/** Writes every screen as plain HTML so it can be drawn without a browser. npx vite-node tools/look/dump.ts OUT */
// @ts-ignore no types needed for this tool
import { JSDOM } from "jsdom";
import fs from "node:fs";
const out = process.argv.at(-1)!; fs.mkdirSync(out, { recursive: true });
const dom = new JSDOM("<!doctype html><body></body>"); (globalThis as any).document = dom.window.document; (globalThis as any).Node = dom.window.Node; (globalThis as any).HTMLElement = dom.window.HTMLElement;
const { mount, mountRoute, mountHaul } = await import("../../src/ui/screens/index");
const { LocalProvider } = await import("../../src/core/boards"); const { newSave, NO_HALL } = await import("../../src/core/meta"); const { hallBonus } = await import("../../src/core/guild"); const { simulate } = await import("../power_sim"); const R = await import("../../src/core/route"); const { fakeZone } = await import("../../tests/meta_fake");
const THU = Date.UTC(2027, 0, 1, 15), kv = new Map<string, string>(), provider = new LocalProvider({ get: (k) => kv.get(k) ?? null, set: (k, v) => void kv.set(k, v) });
const fresh = newSave(4, "Copper Finch 27"); const mid = simulate("x", 45, 0, 18, 14, 3).save; mid.name = "Jack"; mid.marks = 140; mid.scrap += 900; mid.contracts[0].n = 0;
const app = (save: any): any => ({ save, provider, guild: null, hall: NO_HALL, now: () => THU, go() {}, play() {}, persist() {}, async reload() {}, toast() {} });
const A = app(mid), B = app(fresh);
const css = fs.readFileSync("src/ui/kit.css", "utf8").replace(/@import[^;]+;/g, "");
const vars: Record<string, string> = Object.fromEntries([...css.matchAll(/--([\w-]+):\s*([^;]+);/g)].map((m) => [m[1], m[2].trim()]));
async function shot(name: string, draw: (r: HTMLElement) => void) {
  const root = document.createElement("div"); draw(root); await new Promise((r) => setTimeout(r, 15));
  root.querySelectorAll("input").forEach((i) => i.setAttribute("value", (i as HTMLInputElement).value));
  let c = css.replace(/min-height: 100d?vh;/g, "min-height: 844px;").replace(/calc\((\d+)px \* var\(--t\)\)/g, "$1px").replace(/position: fixed;/g, "position: absolute;").replace(/\bbutton\b/g, "xb").replace(/(\.scr \.side \{[^}]*?)display: flex;/, "$1display: block; padding: 10px 14px;").replace(/min-height: 44px; padding: 6px 14px;/, "").replace(/(\.nav xb \{[^}]*?)min-height: 62px;/, "$1height: 62px;").replace(/\.home \.links xb,.*/, (m) => m.replace("min-height: 52px", "height: 52px"));
  let html = root.innerHTML.replace(/<svg class="ic"([^>]*)>/g, (m) => m);
  const sub = (s: string) => s.replace(/var\(--tier, var\(--rule\)\)/g, "var(--tier)").replace(/var\(--(ground|panel|raised|rule|ink|muted|bronze-ink|bronze|verd|danger|hush|head|body)\)/g, (_, k) => vars[k]);
  // the drawing tool has no currentColor inside inline SVG, so give strokes a fixed color
  html = html.replace(/<button class="main"[\s\S]*?<\/button>/g, (b) => b.replace(/currentColor/g, "#1d1206").replace(/class="a"/g, 'stroke="#1d1206"')).replace(/currentColor/g, "#f2e8d8").replace(/class="a"/g, 'stroke="#d99a4e"');
  html = html.replace(/<button /g, "<xb ").replace(/<\/button>/g, "</xb>");
  fs.writeFileSync(`${out}/${name}.html`, `<!doctype html><meta charset="utf-8"><style>@page{size:390px 844px;margin:0;background:#0e1718}:root{${"--tier:#2b454b"}}body{margin:0;background:#0e1718}${sub(c)} .nav{position:static}</style><body>${sub(html)}</body>`);
}
await shot("01-home-new", (r) => mount(r, B, "home")); await shot("02-home", (r) => mount(r, A, "home")); await shot("03-lines", (r) => mount(r, A, "lines")); await shot("04-gear", (r) => mount(r, A, "gear")); await shot("05-item", (r) => mount(r, A, "item", mid.equipped.tool)); await shot("06-depot", (r) => mount(r, A, "depot")); await shot("07-ringers", (r) => mount(r, A, "ringers")); await shot("08-power", (r) => mount(r, A, "power"));
await shot("09-findguild", (r) => mount(r, A, "findguild"));
await provider.act(mid, { a: "create", name: "Night Ferry" }, THU - 9 * 864e5); { const g = (await provider.guild(mid, THU))!; for (const x of (await provider.guilds(mid, THU))[1].members.slice(0, 11)) g.members.push({ ...x, role: "ringer" }); g.rooms.armory = 6; g.rooms.infirmary = 4; g.rooms.belltower = 2; g.fund = 460; g.war!.ours[4].push({ member: mid.id, name: "Jack", score: 9120, at: 1 }); g.war!.ours[0].push({ member: mid.id, name: "Jack", score: 7000, at: 1 }); g.raid!.left *= 0.4; g.raid!.hits = g.members.slice(0, 6).map((m, i) => ({ member: m.id, name: m.name, score: 9000 - i * 1300 })); A.guild = g; A.hall = hallBonus(g, g.members[0], THU); }
await shot("10-guild", (r) => mount(r, A, "guild")); await shot("11-members", (r) => mount(r, A, "members")); await shot("12-war", (r) => mount(r, A, "war")); await shot("13-raid", (r) => mount(r, A, "raid")); await shot("14-boards", (r) => mount(r, A, "boards", "daily")); await shot("15-boards-guild", (r) => mount(r, A, "boards", "ladder")); await shot("16-contracts", (r) => mount(r, A, "contracts")); await shot("17-store", (r) => mount(r, A, "store")); await shot("18-settings", (r) => mount(r, A, "settings")); await shot("19-profile", (r) => mount(r, A, "profile"));
const run = R.startRun(mid, { mode: "line", now: THU, seed: 5 }); R.pickOffer(run, 0); R.applyResult(run, fakeZone(R.configFor(run, run.current!))); await shot("20-route", (r) => mountRoute(r, A, run, () => {}, () => {})); while (!run.over) { R.pickOffer(run, 0); R.applyResult(run, fakeZone(R.configFor(run, run.current!))); } const haul = R.bank(mid, run, A.hall); await shot("21-haul", (r) => mountHaul(r, A, run, haul, () => {}));
{ const { mountGuild } = await import("../../src/ui/screens/guild"); await shot("22-guildweek", (r) => mountGuild(r, A, "week")); }
