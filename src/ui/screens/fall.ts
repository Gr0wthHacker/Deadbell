/** After a fall: what struck, how to answer it, how close it was, and the one thing at home that would help most. */
import { FOE_NOTES } from "../../core/book";
import { FOES, JOBS, type FoeId } from "../../core/data";
import { bossOf, lineOf } from "../../core/lines";
import { openMarks, markCount, MARKS } from "../../core/marks";
import { matchup, power, recommendedPower } from "../../core/meta";
import { fullLeft, MODES, modeOpen, modesOf } from "../../core/modes";
import { dayKey, type Run } from "../../core/route";
import type { App } from "./app";
import { art, bar, h } from "./dom";
import { needs } from "./sides";

const small1 = (s: string) => s.charAt(0).toLowerCase() + s.slice(1);
/** what to do about each thing that is not one of them */
const CAUSE: Record<string, [name: string, pic: string, glyph: string, counter: string]> = {
  fire: ["Fire", "firebomb", "fire", "Step out of it at once. It burns low after a few seconds"], boom: ["A blast you stood too near", "firebomb", "setoff", "Stand three long steps back before you set anything off. Padded clothes take a third of it"], acid: ["A Blister that burst", "foe_blister", "boss", "Drop it from range, then wait for the burst before you walk by"], spit: ["A Gob's spit", "foe_gob", "boss", "Keep a wall between you, then close in on it"],
  shock: ["A live cable", "tin", "volt", "Cross when the sparks stop. It runs flat for a while after a crowd"], crush: ["Something heavy that fell", "job_gather", "down", "Look at the mark on the ground, and stand to the side of it"], tram: ["A passing tram", "tab_ride", "tram", "A horn sounds first. Be off the rails before the bell stops"], runaway: ["A runaway tram", "tab_ride", "tram", "Step to the side of its track, never along it"],
  spores: ["Spores", "rule_spores", "smoke", "Go round the clouds, and never fight inside one"], cold: ["The cold", "rule_whiteout", "fire", "Go from fire to fire. Any fire will do, yours too"], slam: ["A ground slam", "job_boss", "boss", "When the red ring shows, dash out of it. The dash itself can't be hit"], cave: ["The falling street", "job_lamps", "dash", "Keep moving toward the next lamp"],
};
/** Name, picture and counter for whatever struck last. */
export function killer(by: string): { name: string; pic: string; glyph: string; counter: string; foe?: FoeId } | null {
  const f = FOES[by as FoeId]; if (f) return { name: f.name.startsWith("The ") ? f.name : `${/^[AEIOU]/.test(f.name) ? "An" : "A"} ${f.name}`, pic: `foe_${by}`, glyph: "boss", counter: FOE_NOTES[by as FoeId]?.weak || f.line, foe: by as FoeId };
  const c = CAUSE[by]; return c ? { name: c[0], pic: c[1], glyph: c[2], counter: c[3] } : null;
}
/** How far it was, in words and a share. Null when it had hardly begun. */
export function nearly(run: Run): { text: string; share: number } | null {
  const p = run.played.at(-1), k = p?.result.near ?? 0; if (!p || p.result.cleared || k < 0.08) return null; const z = p.offer.spec, pc = Math.round(k * 100);
  return z.job === "boss" ? { text: k > 0.94 ? "The boss was down. Only the tram was left" : `${FOES[bossOf(z)].name} had ${100 - pc}% health left`, share: k } : { text: k >= 0.95 ? "The job was done. Only the tram was left" : `${JOBS[z.job].name}: ${pc}% done`, share: k };
}
export interface Step { pic: string; glyph: string; text: string; label: string; go: () => void }
/** The best thing to do now that isn't another try: weld and gear come first, since they last. up: the best upgrade that can be paid for, as a share of Power. */
export function bestStep(app: App, line: number, own: { weld: Step | null; up: (Step & { share: number }) | null }): Step | null {
  const s = app.save, m = modesOf(s), day = dayKey(app.now()), pw = power(s, app.hall);
  if (own.weld) return own.weld; if (own.up && own.up.share >= 0.02) return own.up;
  if (m.falls >= 2 && fullLeft(s, day) > 0) { const id = needs(s).find((q) => modeOpen(s, q)); if (id) return { pic: MODES[id].pic, glyph: MODES[id].glyph, text: `${MODES[id].name} pays ${small1(MODES[id].pays)}`, label: "Side ride", go: () => app.go("sides", id) }; }
  const l = openMarks(s).find((q) => q < line && /Easy|Even/.test(matchup(pw, recommendedPower(q)).word)); if (l) return { pic: `plan_${lineOf(l).first}`, glyph: "tram", text: `${lineOf(l).name} still has ${MARKS - markCount(s, l)} ${MARKS - markCount(s, l) === 1 ? "mark" : "marks"} to pay`, label: `Line ${l}`, go: () => app.go("lines", l) };
  return own.up;
}
/** The plate itself. Null for a fall nothing is known about. */
export function fallPlate(app: App, run: Run): HTMLElement | null {
  const r = run.played.at(-1)?.result, k = r?.died && r.by ? killer(r.by) : null; if (!k) return null; const c = nearly(run), falls = run.mode === "line" ? modesOf(app.save).falls : 0;
  return h("div.panel.fr-dark.fallbox", null, h("div.r", null, h("span.coin.fc.red", { style: "width:70px;height:70px", ...(k.foe ? { "data-hint": `foe:${k.foe}` } : {}) }, art(k.pic, 70, k.glyph)), h("div.grow", null, h("h3", null, `${k.name} got you`), h("p.counter", null, `${k.counter}.`))),
    c && h("div.nearly", null, h("div.r", null, h("span", null, c.text), h("b", null, c.share >= 0.7 ? "Nearly there" : "")), bar(c.share, "b", c.text)),
    falls >= 2 && h("p.boxsent", null, art("chest", 38, "chest"), h("span", null, `The depot sends a box ahead of your next try: ${falls > 2 ? "a gun or a piece of junk" : "two pieces of junk"}, and you take one. It stops when you win.`)));
}
