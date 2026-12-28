/** The verdict and the bars, drawn the same on the card on the ground, in the bag, on the bench and at the trader. */
import { gunOf, hybridOf, type Build } from "../core/parts";
import { WEAPONS } from "../core/data";
import { stats, telling, verdict, type Stat, type Verdict, type Word } from "../core/compare";
import { h } from "../ui/screens/dom";

/** a shape for each word, so it reads without the color */
export const SHAPE: Record<Word, [string, string]> = { Better: ["▲", "up"], Worse: ["▼", "dn"], "About even": ["=", "eq"], Different: ["◆", "mix"] };
export function badge(v: Verdict | null, plain = ""): HTMLElement { const [s, c] = v ? SHAPE[v.word] : ["", "eq"]; return h("span.vb", { class: c }, s ? h("i", { "aria-hidden": "true" }, s) : null, v ? v.word : plain); }
/** the gun itself, without what is stuck on it, for narrow places */
export const short = (b: Build): string => hybridOf(b)?.name ?? WEAPONS[b.a].name;
/** the word, then why, on one line */
export const said = (v: Verdict): HTMLElement => h("span.vsay", null, badge(v), h("span", null, v.why));
/** one line of the rating: its name, the bar, and the change. The end piece is what is won or lost */
export function meter(s: Stat): HTMLElement {
  const cls = s.side > 0 ? "up" : s.side < 0 ? "dn" : "eq", was = s.was ?? s.bar, lo = Math.min(was, s.bar), W = (v: number) => `${(v * 100).toFixed(1)}%`, right = s.change === undefined ? s.value : s.side ? `${s.side > 0 ? "▲" : "▼"} ${s.change}` : "=";
  return h("div.mtr", { class: cls, role: "img", "aria-label": `${s.name} ${s.value}${s.change ? `, ${s.change}` : ""}` }, h("span", null, s.name), h("i.mbar", null, h("i", { style: `width:${W(lo)}` }), s.side ? h("u", { style: `width:${W(Math.max(0.03, Math.abs(s.bar - was)))}` }) : null), h("em", null, right));
}
export const meters = (a: Build, b: Build | null, most = 5): HTMLElement[] => telling(stats(gunOf(a), b ? gunOf(b) : null), most).map(meter);
/** two guns side by side: one's bars run left, the other's right, the better end lit */
export function duel(a: Build, b: Build): HTMLElement[] {
  const x = stats(gunOf(a), gunOf(b)), y = stats(gunOf(b), gunOf(a)); const W = (v: number) => `width:${(v * 100).toFixed(1)}%`;
  return x.map((s, i) => h("div.duel", { role: "img", "aria-label": `${s.name}: ${y[i].value} against ${s.value}` }, h("em", { class: s.side < 0 ? "win" : "" }, y[i].value), h("i.mbar.l", null, h("i", { class: s.side < 0 ? "win" : "", style: W(y[i].bar) })), h("span", null, s.name), h("i.mbar", null, h("i", { class: s.side > 0 ? "win" : "", style: W(s.bar) })), h("em", { class: s.side > 0 ? "win" : "" }, s.value)));
}
export const against = (a: Build, b: Build): Verdict => verdict(gunOf(a), gunOf(b));
