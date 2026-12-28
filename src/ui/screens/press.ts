/** The junk press at home: five pieces from the box, the odds they give, a lever, and the gun that comes out. */
import { goodFor, stats, telling } from "../../core/compare";
import { WEAPONS } from "../../core/data";
import { buildOf, isTool, itemName, TIERS, tierOfLine, type Item } from "../../core/gear";
import { homeOdds, pressLevels, spare } from "../../core/homebench";
import { item, JUNK_ROOM } from "../../core/meta";
import { gunOf, PARTS } from "../../core/parts";
import { part } from "../../play/art";
import { pips } from "../../play/bench";
import { KIN, oddsList, PRESS, Press, staySay } from "../../play/pressart";
import { meter, short } from "../../play/rating";
import "../look-bench.css";
import { mark } from "../tips";
import type { App } from "./app";
import { verdictLine } from "./bench";
import { change, h, ic, lively, screen, soft } from "./dom";
import { bare, faceOff, HANDS, tuned, weakHand } from "./guns";

let on: number[] = [], out: number | null = null, last = -1, every = false, busy = false;
export function mountPress(root: HTMLElement, app: App): void {
  const s = app.save, was = root.querySelector(".pressscr"), redo = () => mountPress(root, app); if (!was) { on = []; out = null; last = -1; every = false; busy = false; } on = on.filter((i) => s.junk[i]); const scroll = root.scrollTop, at = (document.activeElement as HTMLElement | null)?.dataset?.b ?? "";
  const got = out === null ? null : s.items.find((i) => i.id === out && isTool(i)) ?? null, need = PRESS - on.length, parts = on.map((i) => s.junk[i]), short1 = PRESS - s.junk.length, m = new Press();
  const tap = (i: number) => { if (busy) return; out = null; const k = on.indexOf(i); if (k >= 0) on.splice(k, 1); else { if (on.length >= PRESS) on.shift(); on.push(i); } last = i; every = false; app.sound?.("uitap", { vol: 0.5 }); redo(); };
  const fill = () => { if (busy) return; out = null; on.push(...spare(s, on)); last = -1; app.sound?.("uitap", { vol: 0.5 }); redo(); };
  const pull = async () => {
    if (busy || need) return; busy = true; const o = homeOdds(s, parts), went = [...parts], ok = await change(root, app, "", () => {}, "pressGun", on.join()); if (!ok) { busy = false; return redo(); }
    const it = s.items[s.items.length - 1]; app.persist(); on = []; last = -1; const show = () => { busy = false; out = it.id; if (!root.querySelector(".pressscr")) return; redo(); app.sound?.("bn_made"); app.stage?.play("equip"); root.querySelector<HTMLElement>('[data-b="h0"]')?.focus?.({ preventScroll: true }); };
    if (!lively(app)) return show(); root.querySelectorAll<HTMLElement>(".jp-slot").forEach((e) => { e.className = "jp-slot empty"; e.replaceChildren(); }); root.querySelector(".pressscr")?.classList.add("going"); m.pull(went, o.guns.map((q) => q.w), it.kind as never, (n, delay = 0, vol = 1) => app.sound?.(n, { delay, vol }), show);
  };
  const take = async (it: Item, k: 0 | 1) => { const ok = await change(root, app, "", () => {}, "equip", it.id, HANDS[k]); if (ok) { app.stage?.play("equip"); app.sound?.("upgrade"); app.go("bench", it.id); } else redo(); };
  const result = (it: Item): (HTMLElement | false)[] => {
    const b = buildOf(it), weak = weakHand(s), v = weak.it ? faceOff(it, weak.it) : null, fresh = s.items.filter((i) => isTool(i) && i.id !== it.id && i.kind === it.kind).length === 0; m.show(it.kind as never, "got");
    return [m.el, h("div.jp-made", { role: "status" }, h("b.hb-title", null, bare(it)), h("p.small", null, `${fresh ? "New to you. " : ""}${TIERS[it.tier].name}, level ${it.lv}. ${goodFor(gunOf(b))}`), b.parts.length > 0 && h("p.small.good", null, `The ${PARTS[b.parts[0]].name.toLowerCase()} stayed on it`)), !!v && verdictLine(v, `next to your ${bare(weak.it!)}`), h("div.hb-bars", null, telling(stats(tuned(it), weak.it ? tuned(weak.it) : null), 4).map(meter)),
      h("div.hb-acts", null, ([0, 1] as const).map((x) => { const old = item(s, HANDS[x]); return h("button.side", { "data-b": `h${x}`, onclick: () => void take(it, x), "aria-label": `Take ${itemName(it)} in hand ${x + 1}${old ? `, in place of ${bare(old)}` : ""}` }, h("span.hb-two", null, h("b", null, `Hand ${x + 1}`), h("small", null, old ? `for ${short(buildOf(old))}` : "free"))); }), h("button.side", { "data-b": "see", onclick: () => app.go("bench", it.id) }, h("span.hb-two", null, h("b", null, "Keep it"), h("small", null, "on the rack"))))];
  };
  const load = (): (HTMLElement | false)[] => {
    const o = parts.length ? homeOdds(s, parts) : null, [lo, hi] = pressLevels(s, parts), tier = TIERS[tierOfLine(Math.min(30, s.lineOpen))].name;
    return [h("div.jp-works", null, m.el, h("div.jp-slots", { role: "group", "aria-label": "In the hopper" }, Array.from({ length: PRESS }, (_, k) => (on[k] === undefined ? h("span.jp-slot.empty", { "aria-hidden": "true" }) : h("button.jp-slot", { "data-b": `o${k}`, "aria-label": `Take the ${PARTS[parts[k]].name.toLowerCase()} out`, onclick: () => tap(on[k]) }, part(parts[k], 38)))))),
      o ? oddsList(o, every ? 99 : 6, () => { every = true; redo(); }) : h("p.small.jp-stay", null, `Put in ${PRESS} pieces of junk and one gun comes out. What you put in changes the odds.`),
      !!o && h("p.jp-stay", null, `${staySay(o)}. ${tier}, level ${lo === hi ? lo : `${lo} to ${hi}`}`),
      h("button.main", { "data-b": "pull", disabled: need > 0, onclick: () => void pull() }, "Pull the lever", h("small", null, need > 0 ? (short1 > 0 ? `Needs ${short1} more junk from a ride` : `Put in ${need} more`) : `Uses up ${PRESS} junk`))];
  };
  const box = h("div.hb-box", { role: "group", "aria-label": "Junk" }, s.junk.map((id, i) => { const k = on.includes(i); return h("button.hb-part", { class: k ? " on" : "", "data-b": `j${i}`, "aria-pressed": String(k), "aria-label": `${PARTS[id].name}. Leans toward ${KIN[id].map((w) => WEAPONS[w].name).join(" and ")}`, onclick: () => tap(i) }, part(id, 38), pips(id), h("small", null, soft(PARTS[id].name))); }), Array.from({ length: Math.max(0, 6 - s.junk.length) }, () => h("span.hb-part.empty", { "aria-hidden": "true" })));
  const p = last >= 0 ? s.junk[last] : null;
  screen(root, app, { title: "Junk press", back: "bench", tab: "home", cls: `see pressscr${parts.length || got ? " loaded" : ""}${was ? " again" : ""}` }, h("div.jp-cols", null, h("section.panel.fr-screws.jp-bench", null, ...(got ? result(got) : load())),
    h("div", null, h("div.hb-head", null, h("h2.withq", null, `Junk, ${s.junk.length} of ${JUNK_ROOM}`, mark("word:press")), need > 0 && s.junk.length > on.length && h("button.side.tiny.jp-way", { "data-b": "fill", onclick: fill }, on.length ? "Fill the rest" : "Fill with spares")), box, h("p.small.jp-kin", { "aria-live": "polite" }, p ? `${PARTS[p].name}: leans toward the ${WEAPONS[KIN[p][0]].name} and the ${WEAPONS[KIN[p][1]].name}` : got ? "Tap junk to load it again" : "Better junk makes a stronger gun"))));
  if (was) root.scrollTop = scroll; else app.stage?.view("depot", { focus: "workshop" }); void ic; if (at) root.querySelector<HTMLElement>(`[data-b="${at}"]:not([disabled])`)?.focus?.({ preventScroll: true });
}
