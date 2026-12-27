import { JOBS, MIXES, RINGERS, RULES, BIOMES, FOES, type RuleId } from "../../core/data";
import type { Prize } from "../../core/events";
import { TITLES, titleOf } from "../../core/events";
import { FINDS } from "../../core/finds";
import { itemName, slotName, TIERS, SLOTS } from "../../core/gear";
import { Act, bestUpgrade, CONTRACT_BY_ID, levelFromXp, matchup, power, powerSources, recommendedPower, routeSwaps } from "../../core/meta";
import { deepRules, MODE_NAME, rerollRoute, runScore, type Haul, type Offer, type Run } from "../../core/route";
import type { App } from "./app";
import { gain as worth } from "./depot";
import { bar, h, ic, n, screen } from "./dom";

// ------------------------------------------------------------------ title screen. The depot shows behind it.
export function mountHome(root: HTMLElement, app: App): void {
  const s = app.save, pw = power(s, app.hall), deep = s.lineOpen > 30, level = deep ? 31 + s.deepest : s.lineOpen, m = matchup(pw, recommendedPower(level)), up = bestUpgrade(s, app.hall), first = s.stats.runs === 0;
  screen(root, app, { tab: "home", cls: "home" },
    h("header.top", null, h("button.grow", { onclick: () => app.go("profile") }, h("h3", null, s.name), h("p.sub", null, `${titleOf(s) ? `${titleOf(s)}. ` : ""}${RINGERS[s.ringer].name}, level ${levelFromXp(s.ringerXp[s.ringer]).lv}`)), h("button.iconbtn", { onclick: () => app.go("store"), "aria-label": "Store" }, ic("store")), h("button.iconbtn", { onclick: () => app.go("settings"), "aria-label": "Settings" }, ic("settings"))),
    h("button.pw", { onclick: () => app.go("power") }, h("div.home-power", null, h("span.bignum", null, n(pw)), h("h3", null, "Power")), h("p.muted.small", null, "How strong you are. Tap to see what adds to it")),
    h("div.space"),
    h("div.base", null,
      up && up.gain > 0 && !first && h("button.panel", { style: "display:flex;align-items:center;gap:12px;width:calc(100% - 32px)", onclick: () => (up.kind === "build" ? app.go("depot") : app.go("item", up.id)) }, ic("up"), h("div.grow", null, h("h3", null, up.kind === "build" ? `Build the ${up.name}` : `Upgrade your ${up.name}`), h("p.small.good", null, `You can afford it. Adds ${n(up.gain)} Power`)), ic("next", 18)),
      h("div.panel", null, h("div", { style: "display:flex;gap:12px;align-items:center" }, h("div.grow", null, h("h2", { style: "margin:0" }, deep ? `Deep Line, depth ${level - 30}` : `Line ${level}`), h("p.small.muted", null, first ? "Three stops, then the terminus. About 15 minutes" : `${m.word}. ${m.line}`)), h("div.right", null, h("div.num", null, n(recommendedPower(level))), h("div.small.muted", null, "Power needed"))),
        h("button.main", { style: "margin-top:12px", onclick: () => (deep ? app.go("lines") : app.play({ mode: "line", level })) }, ic("tram"), deep ? "Choose the rule" : first ? "Ride the first line" : `Ride line ${level}`)),
      h("div.links", null, h("button", { onclick: () => app.go("lines") }, ic("map", 20), "All rides"), h("button", { onclick: () => app.go("contracts") }, ic("contract", 20), "Contracts"), h("button", { onclick: () => app.go("ringers") }, ic("person", 20), "Ringers"))));
}

// ------------------------------------------------------------------ every way to play
export function mountLines(root: HTMLElement, app: App): void {
  const s = app.save, pw = power(s, app.hall), ranked = async (id: "daily" | "weekly", el: HTMLElement) => { const left = await app.provider.triesLeft(id, s, app.now()); el.textContent = left === null ? "" : left > 0 ? `${left} ranked ${left === 1 ? "try" : "tries"} left` : "Tries used. You can still practice"; };
  const d = h("p.small.gold"), w = h("p.small.gold"); void ranked("daily", d); void ranked("weekly", w);
  const start = (mode: "daily" | "weekly") => async () => { const left = await app.provider.triesLeft(mode, s, app.now()); app.play({ mode }, left === 0); };
  const row = (i: string, name: string, line: string, go: () => void, extra?: HTMLElement) => h("button", { onclick: go }, h("div.plate", null, ic(i)), h("div.grow", null, h("h3", null, name), h("p.small.muted", null, line), extra), ic("next", 18));
  const deep = s.lineOpen > 30, top = Math.min(30, s.lineOpen);
  const lines = Array.from({ length: Math.min(30, top + 2) }, (_, i) => i + 1).reverse();
  screen(root, app, { title: "Rides", sub: `Your Power is ${n(pw)}`, back: "home", tab: "home" },
    h("h2", null, "Same kit for everyone"),
    h("div.rows", null, row("bell", "Daily Bell", "One zone. The same for every player today", start("daily"), d), row("flag", "Weekly Line", "Three zones and a boss. Best of three", start("weekly"), w), row("trophy", "All contests", "What is on now, and what you can win", () => app.go("events"))),
    h("h2", null, "Your own gear"),
    h("div.rows", null, row("endless", "Long Night", "Last as long as you can in one zone", () => app.play({ mode: "night" })), row("tram", "Single stop", `One zone at line ${top}, about 4 minutes`, () => app.play({ mode: "single", level: top }))),
    deep && [h("h2", null, `Deep Line, depth ${s.deepest + 1}`), h("p.note", { style: "margin-top:0;margin-bottom:10px" }, `Needs ${n(recommendedPower(31 + s.deepest))} Power. Choose the rule for this depth`),
      h("div.rows", null, deepRules(s, s.deepest + 1).map((r: RuleId) => row("noise", RULES[r].name, `${RULES[r].brief}. Score +${Math.round(RULES[r].score * 100)}%`, () => app.play({ mode: "deep", level: 31 + s.deepest, extraRule: r }))))],
    h("h2", null, "Lines"),
    h("ol.route", null, lines.map((l) => {
      const open = l <= s.lineOpen, done = !!s.linesDone[l], m = matchup(pw, recommendedPower(l));
      const body = [h("div.grow", null, h("h3", null, `Line ${l}`), h("p.small.muted", null, !open ? `Finish line ${l - 1} first` : done ? `Best score ${n(s.linesDone[l])}` : m.line)), h("div.right", null, h("div.num", { class: open && m.word !== "Easy" && m.word !== "Even" ? "bad" : "" }, n(recommendedPower(l))), h("div.small.muted", null, open ? m.word : "Power"))];
      return h("li", { class: done ? "done" : l === s.lineOpen ? "now" : "" }, h("div.rail", null, h("span.stop")), open ? h("button", { onclick: () => app.play({ mode: "line", level: l }) }, body, ic("next", 18)) : h("div.body.shut", null, body, ic("lock", 18)));
    })));
}

// ------------------------------------------------------------------ route cards, between stops
export function mountRoute(root: HTMLElement, app: App, run: Run, pick: (i: number) => void, home: () => void): void {
  const s = app.save, mast = s.depot.mast, swaps = routeSwaps(s, app.hall) - run.routeRerolls, last = run.stop === run.stops - 1 && run.stops > 1;
  const times = ["Dusk", "Evening", "Midnight", "Before dawn"];
  const card = (o: Offer, i: number) => {
    const z = o.spec, m = matchup(run.power, o.rec || 100), foes = Object.keys(MIXES[z.mix].w).filter((f) => f !== "drifter").map((f) => FOES[f as keyof typeof FOES].name + "s");
    return h("button.card", { onclick: () => pick(i) },
      h("div.head", null, h("div.plate", { style: "background:#16262a" }, ic(z.job)), h("div.grow", null, h("h2", { style: "margin:0" }, BIOMES.find((b) => b.id === z.biome)!.name), h("p.small.muted", null, times[z.time])), ic("next", 20)),
      h("div.in", null, h("h3", null, JOBS[z.job].name), h("p.muted", { style: "margin-bottom:10px" }, JOBS[z.job].brief),
        h("div.facts", null,
          z.rules.map((r) => h("div.wide", null, h("div.v.gold", null, RULES[r].name), h("div.small", null, `${RULES[r].brief}. Score +${Math.round(RULES[r].score * 100)}%`))),
          !run.equal && h("div", null, h("div.k", null, "Danger"), h("div.v", { class: m.word === "Hard" || m.word === "Reckless" ? "bad" : "" }, `${m.word}, needs ${n(o.rec)}`)),
          o.reward && h("div", null, h("div.k", null, "Pays"), h("div.v", null, o.reward === "core" ? "Boss core and gear" : `New ${slotName(o.reward).toLowerCase()}`)),
          (mast >= 1 || run.equal) && z.job !== "boss" && h("div.wide", null, h("div.k", null, "Expect"), h("div.v", null, foes.join(", "))))));
  };
  screen(root, app, { title: last ? "The terminus" : run.stops > 1 ? `Stop ${run.stop + 1} of ${run.stops}` : MODE_NAME[run.mode], sub: `${MODE_NAME[run.mode]}${run.mode === "line" ? ` ${run.level}` : ""}. ${last ? "What waits here ends the run" : run.offers.length > 1 ? "Choose where the tram stops" : "Ready when you are"}` },
    run.stops > 1 && h("div.panel", null, h("div", { style: "display:flex;justify-content:space-between" }, h("span", null, `Health ${Math.round(run.hp * 100)}%`), h("span.num", null, `${n(runScore(run))} points`)), bar(run.hp, "d", "Health"), run.finds.length > 0 && h("p.small.muted", { style: "margin-top:8px" }, `Carrying: ${run.finds.map((f) => FINDS.find((x) => x.id === f)?.name ?? f).join(", ")}`)),
    h("div", { style: "margin:0 16px" }, run.offers.map(card)),
    h("div.pair", null, swaps > 0 && run.offers.length > 1 && h("button.side", { onclick: () => { if (rerollRoute(run, routeSwaps(s, app.hall))) mountRoute(root, app, run, pick, home); } }, ic("replay", 20), `New cards (${swaps})`), run.stop > 0 && !run.equal && h("button.side", { onclick: home }, ic("depot", 20), "Ride home with it all")));
}

// ------------------------------------------------------------------ coming home
export function mountHaul(root: HTMLElement, app: App, run: Run, x: Haul, done: () => void, won?: Prize): void {
  const gain = x.power.after - x.power.before, lv = levelFromXp(app.save.ringerXp[run.equal ? app.save.ringer : run.ringer]);
  const words = run.over === "cleared" ? (run.mode === "night" ? "The night is over" : "The line is clear") : run.over === "home" ? "Home safe" : "You went down";
  screen(root, app, { title: words, sub: `${MODE_NAME[run.mode]}${run.mode === "line" ? ` ${run.level}` : ""}. ${n(x.score)} points${x.best ? ", your best yet" : ""}` },
    run.over === "down" && h("p.note", { style: "margin:0 16px 12px" }, "You keep all experience, gear from cleared stops, and half the materials from this one."),
    won && h("div.panel.prize", null, h("div.line", null, ic("trophy", 32), h("div.grow", null, h("h3", null, `${n(won.marks)} marks won`), won.why.map((t) => h("p.small.muted", null, t)), won.titles.map((t) => h("p.small.gold", null, `New title: ${TITLES[t].name}`))))),
    x.opened.length > 0 && h("div.panel", null, x.opened.map((t) => h("h3.gold", null, t))),
    h("div.panel", null, h("div", { style: "display:flex;align-items:baseline;gap:10px" }, h("span.bignum", { style: "font-size:40px" }, n(x.power.after)), h("h3", null, "Power"), gain > 0 && h("span.good.num", null, `up ${n(gain)}`)),
      h("p.small.muted", { style: "margin-top:8px" }, x.level.after > x.level.before ? `Level ${x.level.after}, up from ${x.level.before}` : `Level ${x.level.after}. ${n(x.xp)} experience earned`), bar(lv.need ? lv.into / lv.need : 1, "b", "To the next level")),
    x.items.length > 0 && [h("h2", null, "Gear"), h("div.rows", null, x.items.map((i) => h("button", { onclick: () => app.go("item", i.item.id) }, h("div.plate.t", { style: `--tier:${TIERS[i.item.tier].color}` }, ic(i.item.kind || i.item.slot)), h("div.grow", null, h("h3", null, i.name), h("p.small.muted", null, `${i.slot}, level ${i.item.lv}${i.lucky ? ". A tier above this line" : ""}`), (() => { const g = worth(app, (c) => Act.equip(c, i.item.id)); return g > 0 && h("p.small.good", null, `${g} more Power than what you wear`); })()), ic("next", 18)))), h("p.note", null, `A higher tier is certain within ${8 - x.pity} more ${8 - x.pity === 1 ? "stop" : "stops"}.`)],
    h("h2", null, "Brought home"),
    h("div.rows", null, ([["scrap", x.scrap, "Scrap", "Levels up gear and buildings"], ["bronze", x.bronze, "Bronze", "Raises gear tiers"], ["meds", x.meds, "Medicine", "For the Infirmary and Greenhouse"], ["core", x.cores, "Boss cores", "Raise gear tiers"], ["marks", x.marks, "Marks", "Give these to a guild hall"], ["person", x.rescued, "Survivors", "Move into the Bunkhouse"]] as const).filter((r) => r[1] > 0).map(([i, v, a, b]) => h("div", null, h("div.plate", null, ic(i)), h("div.grow", null, h("h3", null, a), h("p.small.muted", null, b)), h("b.num", null, `+${n(v)}`)))),
    x.contracts.length > 0 && [h("h2", null, "Contracts finished"), h("div.rows", null, x.contracts.map((c) => h("div", null, ic("check"), h("div.grow", null, c.text))))],
    h("div.act", null, h("button.main", { onclick: done }, "Back to the depot")));
}

// ------------------------------------------------------------------ power, contracts
export function mountPower(root: HTMLElement, app: App): void {
  const s = app.save, pw = power(s, app.hall), src = powerSources(s, app.hall), max = Math.max(1, ...src.map((x) => x.power)), go: Record<string, () => void> = { gear: () => app.go("gear"), level: () => app.go("ringers"), mastery: () => app.go("gear"), depot: () => app.go("depot"), rank: () => app.go("profile"), hall: () => app.go(s.lineOpen >= 3 ? "guild" : "home") };
  const ics: Record<string, string> = { gear: "gear", level: "person", mastery: "star", depot: "depot", rank: "flag", hall: "guild" };
  const next = Array.from({ length: 60 }, (_, i) => i + 1).find((l) => recommendedPower(l) > pw) ?? 60;
  screen(root, app, { title: "Power", sub: "One number for how strong you are", back: "home", tab: "home" },
    h("div.panel", null, h("div.home-power", null, h("span.bignum", null, n(pw))), h("p.muted", null, next <= 30 ? `Line ${next} asks for ${n(recommendedPower(next))}` : `Depth ${next - 30} asks for ${n(recommendedPower(next))}`), bar(pw / recommendedPower(next), "b"), h("p.small.muted", { style: "margin-top:10px" }, "Attack and health count equally, so growing both helps most.")),
    h("h2", null, "What you would lose without it"),
    h("div.rows", null, src.map((x) => h("button", { onclick: go[x.id] }, h("div.plate", null, ic(ics[x.id])), h("div.grow", null, h("h3", null, x.name), h("p.small.muted", null, x.detail), bar(x.power / max)), h("b.num", null, n(x.power))))),
    h("p.note", null, "Power never counts on the Daily Bell or Weekly Line."));
}
export function mountContracts(root: HTMLElement, app: App): void {
  const s = app.save;
  screen(root, app, { title: "Contracts", sub: "Ways to play for extra pay. They never expire", back: "home", tab: "home" },
    h("div", null, s.contracts.map((c) => { const d = CONTRACT_BY_ID[c.id]; return h("div.panel", null, h("h3", null, d.text), h("p.small.muted", null, d.goal > 1 ? `${c.n} of ${d.goal}` : "Not done yet"), bar(c.n / d.goal, "b"), h("p", { style: "margin-top:10px" }, `Pays ${n(d.pay.scrap)} scrap, ${d.pay.bronze} bronze and ${d.pay.marks} marks, more on higher lines`)); })),
    h("p.note", null, `${n(s.contractsDone)} finished so far. A new one arrives each time you finish one.`));
}
export { SLOTS, itemName };
