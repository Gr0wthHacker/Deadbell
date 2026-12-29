// @vitest-environment jsdom
/** Two guns in one, as one new model: the pack is sound, a gun comes when it is met and goes again, nothing waits for it, and it is the same gun wherever it is drawn. FUSED=/path/to/fused looks at another pack. */
import { existsSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Blob as NodeBlob } from "node:buffer";
import * as THREE from "three";
import { afterEach, describe, expect, it, vi } from "vitest";
import { FLAT_STATS, type ZoneConfig } from "../src/core/contract";
import { WEAPON_IDS, type WeaponId } from "../src/core/data";
import { loadSave, newSave } from "../src/core/meta";
import { HYBRID, HYBRIDS, newKit, type Build } from "../src/core/parts";
import { Sim } from "../src/core/sim";
import { FX_KINDS, FX_WHEN, FLASHES, fusedGuns, fusedOf, FusedStore, lordNames, Motion, MOVES, useNow, type FusedIndex, type MoveJson } from "../src/render/fused";
import { parsePack } from "../src/render/pack";
import { Stage } from "../src/render/stage";
import { View, QUALITY } from "../src/render/view";
import { WELD, weldShow } from "../src/render/weldshow";
import { Bench, gunArt, madeBefore, weldMoment } from "../src/play/bench";
import { fusedPic, hasPic } from "../src/ui/pics";
import type { PeoplePack } from "../src/render/crowd";
// @ts-expect-error plain JavaScript
import { fakeGL } from "../tools/fakegl.mjs";
// @ts-expect-error plain JavaScript
import { packFused } from "../tools/pack64.mjs";

const PUB = join(__dirname, "../public/assets"), PACK = process.env.FUSED ?? join(PUB, "fused"), have = existsSync(`${PACK}.json`), file = (f: string) => { const b = readFileSync(f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length) as ArrayBuffer; }, json = (n: string) => JSON.parse(readFileSync(n, "utf8"));
const list: Required<Pick<FusedIndex, "guns" | "meshes">> = have ? json(`${PACK}.json`) : { guns: {}, meshes: {} }, bin = have ? file(`${PACK}.bin`) : new ArrayBuffer(0), ids = Object.keys(list.guns), one = (id: string): FusedIndex => ({ meshes: list.meshes, guns: { [id]: list.guns[id] } });
const buildFor = (id: string, parts: Build["parts"] = []): Build => ({ a: HYBRID[id].body, b: HYBRID[id].with, parts });
const quiet = new Proxy({}, { get: (_t, k) => (/create\w+Gradient/.test(String(k)) ? () => ({ addColorStop() {} }) : k === "measureText" ? () => ({ width: 1 }) : /ImageData/.test(String(k)) ? (a: number, b: number, w = a, h = b) => ({ data: new Uint8ClampedArray(w * h * 4), width: w, height: h }) : () => {}), set: () => true });
const kit = parsePack(json(join(PUB, "kit.json")), file(join(PUB, "kit.bin"))), people: PeoplePack = { json: json(join(PUB, "people.json")), bin: file(join(PUB, "people.bin")) };
vi.stubGlobal("matchMedia", () => ({ matches: false, addEventListener() {} })); HTMLCanvasElement.prototype.getContext = (() => null) as never;
const world = (id: string, parts: Build["parts"] = []) => { const { gl, canvas, n } = fakeGL(390, 844), view = new View(new THREE.WebGLRenderer({ canvas, context: gl }), kit, people, QUALITY.medium, { make: (width, height) => ({ width, height, getContext: () => quiet }) as never, tex: () => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return t; } }); view.resize(390, 844);
  const k = newKit([HYBRID[id].body]); k.builds = [buildFor(id, parts)]; const cfg: ZoneConfig = { spec: { seed: 5, biome: "oldtown", job: "power", rules: [], line: 8, mix: 1, time: 1 }, ringer: "mara", weapons: [HYBRID[id].body], bell: "hand", gadget: "firebomb", finds: [], level: 0, xp: 0, rerolls: 1, hp: 1, stats: { ...FLAT_STATS }, foeHp: 1000, foeDmg: 0.001, ranked: false, pool: WEAPON_IDS, kit: k }, s = new Sim(cfg); s.foes.length = 0; view.setZone(s);
  const drawn = () => [...(view as unknown as { dyn: Map<string, { mesh: THREE.InstancedMesh }> }).dyn].filter(([, d]) => d.mesh.count > 0).map(([q]) => q), frame = (fire = false) => { s.hp = s.maxHp; s.step({ dir: 0, mag: 0, b: fire ? 128 : 0, aim: 10, dist: 40, pick: 0 } as never); s.foes.length = 0; view.consume(s.ev, s); view.render(s, 1, 1 / 30); }; return { view, s, n, drawn, frame }; };
afterEach(() => { fusedGuns.know({ meshes: {}, guns: {} }); weldShow.end(); document.body.replaceChildren(); document.documentElement.className = ""; madeBefore.clear(); });

describe.skipIf(!have)("the pack", () => {
  it("names only pairs the bench can make, shapes that are there, and moves and effects the game knows", () => {
    expect(ids.length).toBeGreaterThan(0); const nums = (a: unknown, w: string) => { expect(Array.isArray(a) && a.length === 3 && a.every((v) => Number.isFinite(v)), w).toBe(true); };
    const keys = ["n", "parts", "muzzle", "R", "L", "s", "sight", "butt", "mag", "off", "act", "back", "item", "turn", "junk", "flash", "fx"], color = /^#[0-9a-f]{6}$/i;
    const move = (m: MoveJson, w: string) => { expect(MOVES, w).toContain(m.kind); if (["spin", "swing", "step", "open", "lag"].includes(m.kind)) { if (Array.isArray(m.axis)) nums(m.axis, w); else expect(["x", "y", "z", "-x", "-y", "-z"], w).toContain(m.axis); if (m.kind !== "spin") expect(Number.isFinite(m.angle), w).toBe(true); } if (["slide", "pull", "drop"].includes(m.kind)) nums(m.by, w); if (m.kind === "open" && m.when) expect(["fire", "reload"], w).toContain(m.when); if (m.also) move(m.also, w); };
    for (const id of ids) { const g = list.guns[id]; expect(HYBRID[id], id).toBeTruthy(); for (const k of Object.keys(g)) expect(keys, `${id}: ${k}`).toContain(k); expect(list.meshes[g.n], g.n).toBeTruthy(); for (const m of (Array.isArray(g.muzzle[0]) ? g.muzzle : [g.muzzle]) as unknown[]) nums(m, `${id} muzzle`); for (const k of ["sight", "butt", "mag", "off", "act", "back"] as const) if (g[k] !== undefined) nums(g[k], `${id} ${k}`); for (const h of [g.R, g.L]) if (h) for (const k of ["p", "n", "d"] as const) if (h[k]) nums(h[k], `${id} hand ${k}`);
      for (const p of g.parts) { expect(list.meshes[p.n], p.n).toBeTruthy(); nums(p.at, p.n); move(p, p.n); } for (const j of g.junk ?? []) nums(j, `${id} junk`); expect((g.junk ?? []).length, id).toBeLessThan(5); if (g.item) expect(kit.has(g.item[0]), `${id} ${g.item[0]}`).toBe(true); if (g.flash) { expect(FLASHES, id).toContain(g.flash.kind); if (g.flash.col) expect(g.flash.col).toMatch(color); expect(g.flash.size ?? 0.4).toBeLessThan(2); }
      for (const f of g.fx ?? []) { expect(FX_KINDS, id).toContain(f.kind); expect(FX_WHEN, id).toContain(f.when ?? "always"); nums(f.at, id); if (f.kind === "arc") nums(f.to, `${id} arc`); if (f.col) expect(f.col).toMatch(color); expect(f.n ?? 4).toBeLessThan(11); } }
  });
  it("moves every part through standing, firing and a reload without a jump into nowhere, and makes nothing new while it does", async () => {
    const st = new FusedStore(), M = new THREE.Matrix4(), size = new THREE.Vector3(), put = { n: 0, put(_n: string, m: THREE.Matrix4) { this.n++; if (!Number.isFinite(m.elements[0] + m.elements[13])) throw new Error("nowhere"); } }; for (const id of ids) { st.know(one(id), bin); await st.settle(); const f = st.get(id)!; expect(f, id).toBeTruthy(); expect(f.names.length).toBe(f.parts.length + 1); expect(f.len).toBeGreaterThan(0.25); expect(f.len, id).toBeLessThan(1.4); M.makeScale(1.25, 1.25, 1.25);
      const m = new Motion(), u = useNow(), o = new THREE.Matrix4(), run = (k: number) => { u.t += 1 / 60; u.dt = 1 / 60; u.rate = 5; if (k % 12 === 0 && k % 240 < 120) u.shots++; u.reload = k % 240 > 150 ? Math.min(0.99, ((k % 240) - 150) / 80) : -1; u.speed = k % 90 > 45 ? 4.8 : 0; m.step(f, u); m.draw(f, M, f.names, put); };
      for (let k = 0; k < 480; k++) { run(k); let i = 0; f.parts.forEach((p, q) => { if (m.place(f, q, i, o)) { size.setFromMatrixPosition(o); expect(size.distanceTo(p.at), `${id} part ${q}`).toBeLessThan(0.45); } i += p.m.length; }); }
      if (id === ids[0]) { for (let k = 0; k < 20000; k++) run(k); const was = process.memoryUsage().heapUsed; for (let k = 0; k < 6000; k++) run(k); const grew = process.memoryUsage().heapUsed - was; expect(grew / 6000, "bytes a frame").toBeLessThan(200); } }
  });
});

describe.skipIf(!have)("a gun comes when it is met", () => {
  it("each in a file of its own that opens to the same shapes, and the list alone is small", async () => {
    const out = mkdtempSync(join(tmpdir(), "fused")), asked: string[] = []; try {
      const sizes = packFused(join(PACK, ".."), out, PACK.split("/").pop()!) as Record<string, number>, name = PACK.split("/").pop()!; expect(Object.keys(sizes).sort()).toEqual([...ids].sort()); expect(existsSync(join(out, `${name}.bin`))).toBe(false); expect(readFileSync(join(out, `${name}.json`)).length).toBeLessThan(210 * 90); const L = Object.values(sizes); console.log(`a fused gun as it is sent: ${Math.round(Math.min(...L) / 1024)} to ${Math.round(Math.max(...L) / 1024)} KB, the list ${readFileSync(join(out, `${name}.json`)).length} bytes`);
      vi.stubGlobal("Blob", NodeBlob); vi.stubGlobal("fetch", async (u: string) => { asked.push(u); const f = join(out, u.replace("assets/", "")); return existsSync(f) ? { ok: true, json: async () => json(f) } : { ok: false, status: 404 }; });
      const st = new FusedStore(`assets/${name}`); expect(st.get(st.pair(HYBRID[ids[0]].body, HYBRID[ids[0]].with))).toBeNull(); expect(asked).toEqual([]); await st.load(); expect(asked).toHaveLength(1); for (let i = 0; i < 5; i++) st.tick(); expect(asked, "nothing comes unasked").toHaveLength(1);
      const id = ids[ids.length - 1]; expect(st.get(id)).toBeNull(); expect(st.get(id)).toBeNull(); expect(asked).toHaveLength(2); await st.settle(); const f = st.get(id)!; expect(f.pair).toBe(id); const raw = parsePack(list as never, bin); for (const n of f.names) for (const k of ["position", "normal", "color", "mat"]) expect(Array.from(f.pack.geometry(n).getAttribute(k).array), `${n} ${k}`).toEqual(Array.from(raw.geometry(n).getAttribute(k).array)); expect(f.info).toEqual(list.guns[id]);
    } finally { rmSync(out, { recursive: true, force: true }); vi.unstubAllGlobals(); vi.stubGlobal("matchMedia", () => ({ matches: false, addEventListener() {} })); }
  });
  it("a pack that was not cut, as on the dev server, is fetched whole once, and not before a gun is wanted", async () => {
    const asked: string[] = []; vi.stubGlobal("fetch", async (u: string) => { asked.push(u); return { ok: true, json: async () => list, arrayBuffer: async () => bin }; }); const st = new FusedStore("assets/fused"); await st.load(); for (let i = 0; i < 5; i++) st.tick(); expect(asked).toEqual(["assets/fused.json"]); for (const id of ids.slice(0, 3)) st.get(id); await st.settle(); for (const id of ids.slice(0, 3)) expect(st.get(id)!.pair).toBe(id); expect(asked).toEqual(["assets/fused.json", "assets/fused.bin"]);
  });
  it("one that does not come is asked for again later, and the pair goes on in its old look", async () => {
    let n = 0; vi.stubGlobal("fetch", async () => { n++; return { ok: false, status: 500 }; }); const st = new FusedStore(); st.know({ files: { [ids[0]]: "x.json" } }); expect(st.get(ids[0])).toBeNull(); await new Promise((r) => setTimeout(r, 5)); for (let i = 0; i < 100; i++) { st.tick(); expect(st.get(ids[0])).toBeNull(); } expect(n).toBe(1); for (let i = 0; i < 600; i++) st.tick(); st.get(ids[0]); expect(n).toBe(2);
  });
  it("lets go of guns nobody asks for, and tells whoever made copies", async () => {
    if (ids.length < 12) return; const st = new FusedStore(), gone: string[] = []; st.onGone.add((f) => gone.push(f.pair)); st.know(list, bin); await st.settle(); expect(st.size).toBe(ids.length); for (let i = 0; i < 400; i++) { st.get(ids[0]); st.tick(); } expect(st.size).toBe(10); expect(gone).toHaveLength(ids.length - 10); expect(gone).not.toContain(ids[0]); expect(st.get(gone[0])).toBeNull(); await st.settle(); expect(st.get(gone[0])).toBeTruthy();
  });
});

describe.skipIf(!have)("in the street", () => {
  it("is drawn the old way until the model is there, then swaps with no new shader, and its junk stays on", async () => {
    const id = ids[0], q = HYBRID[id], w = world(id, ["battery"]); for (let i = 0; i < 6; i++) w.frame(); expect(w.drawn()).toContain(q.body); expect(w.drawn()).toContain(q.with); expect(w.drawn()).toContain("cell"); const made = w.n.compiled; fusedGuns.know(one(id), bin);
    let k = 0; while (!fusedOf(buildFor(id)) && k++ < 60) w.frame(); expect(k).toBeLessThan(40); w.frame(); const f = fusedOf(buildFor(id))!; for (const n of f.names) expect(w.drawn(), n).toContain(n); if (q.with !== q.body) expect(w.drawn()).not.toContain(q.with); expect(w.drawn()).not.toContain(q.body); expect(w.drawn()).toContain("cell"); for (let i = 0; i < 40; i++) w.frame(i > 5); expect(w.n.compiled, "shaders").toBe(made); expect(w.s.shotN).toBeGreaterThan(0);
    fusedGuns.know({ meshes: {}, guns: {} }); w.frame(); expect(w.drawn()).toContain(q.body); expect(w.drawn().some((n) => n.startsWith("f_"))).toBe(false); w.view.dispose();
  }, 60000);
  it("lies on the ground as the same gun, and wears the finish of a Lord set in the hands", async () => {
    const id = ids[ids.length - 1], w = world(id); fusedGuns.know(one(id), bin); await fusedGuns.settle(); w.view.wear({ outfit: {}, bell: "", tram: "", trail: "", gun: "gun_ember", decor: [], rung: "" } as never); const f = fusedOf(buildFor(id))!; w.s.picks.push({ id: 991, k: "gun", gun: buildFor(id, ["battery"]), x: w.s.x + 1.5, y: w.s.y, n: 1, t: 1 } as never); w.s.step = (() => {}) as never; w.frame(); for (const n of lordNames(f, "gun_ember")) expect(w.drawn(), n).toContain(n); for (const n of f.names) expect(w.drawn(), n).toContain(n); w.view.dispose();
  }, 60000);
  it("shoots, stands and replays exactly as before: the model changes no number", () => { const run = (on: boolean) => { const id = ids[0], w = world(id); if (on) fusedGuns.know(one(id), bin); else fusedGuns.know({ meshes: {}, guns: {} }); for (let i = 0; i < 80; i++) w.frame(i % 40 > 8); const h = w.s.hash(); w.view.dispose(); return h; }; expect(run(true)).toBe(run(false)); }, 60000);
});

describe.skipIf(!have)("at home", () => {
  it("an old save with a welded gun in hand shows the new model, in its finish, with its junk", async () => {
    const id = ids[0], q = HYBRID[id], s = newSave(3, "Me", 1e12), t = s.items.find((i) => i.id === s.equipped.tool)!; t.kind = q.body; t.weld = { b: q.with, parts: ["battery"] }; const save = loadSave(JSON.stringify(s))!; expect(save.items.find((i) => i.id === save.equipped.tool)!.weld).toEqual({ b: q.with, parts: ["battery"] });
    const { gl, canvas, n } = fakeGL(390, 844), stage = new Stage(new THREE.WebGLRenderer({ canvas, context: gl }), kit, people), shown = () => { const L: string[] = []; stage.scene.traverseVisible((o) => { const m = o as THREE.Mesh; if (m.isMesh && m.geometry?.name) L.push(m.geometry.name); }); return L; }; stage.set(save, null); stage.view("home"); for (let i = 0; i < 4; i++) stage.render(0.05, 390, 844); expect(shown()).toContain(q.body); const made = n.compiled;
    fusedGuns.know(one(id), bin); await fusedGuns.settle(); for (let i = 0; i < 4; i++) stage.render(0.05, 390, 844); const f = fusedOf(buildFor(id))!; for (const k of f.names) expect(shown(), k).toContain(k); expect(shown()).toContain("cell"); expect(shown()).not.toContain(q.body); expect(n.compiled).toBe(made); save.cosmetics.gun = "gun_tide"; stage.set(save, null); for (let i = 0; i < 3; i++) stage.render(0.05, 390, 844); for (const k of f.names) expect(shown(), k).toContain(k); stage.dispose();
  }, 60000);
});

describe("on the bench", () => {
  const pair = HYBRIDS.find((q) => q.id === "nailer+sawcaster")!, sim = () => { const s = new Sim({ spec: { seed: 5, biome: "oldtown", job: "power", rules: [], line: 3, mix: 1, time: 1 }, ringer: "mara", weapons: ["nailer", "sawcaster"], bell: "hand", gadget: "firebomb", finds: [], level: 0, xp: 0, rerolls: 1, hp: 1, stats: { ...FLAT_STATS }, foeHp: 1, foeDmg: 1, ranked: false, pool: WEAPON_IDS }); s.foes.length = 0; return s; };
  const tap = (b: Bench, n: number) => (b.el.querySelectorAll<HTMLElement>(".wt.gun")[n]).click();
  it("shows a pair nobody has made as an outline with the word New, and in full once it was made", () => {
    const sent: number[][] = [], b = new Bench(sim(), (...a) => void sent.push(a as number[])); document.body.append(b.el); tap(b, 0); tap(b, 1); expect(b.el.querySelector(".bout b")!.textContent).toBe(`New: ${pair.name}`); expect(b.el.querySelector(".bout .gunart")!.className).toContain("unseen"); madeBefore.add(pair.id); tap(b, 1); tap(b, 1); expect(b.el.querySelector(".bout b")!.textContent).toBe(pair.name); expect(b.el.querySelector(".bout .gunart")!.className).not.toContain("unseen"); expect(b.el.querySelectorAll(".wt .unseen").length).toBe(0);
  });
  it("plays the moment when two guns were joined, names the gun, and a tap or a key ends it", () => {
    const s = sim(), b = new Bench(s, () => {}); document.body.append(b.el); tap(b, 0); tap(b, 1); b.el.querySelector<HTMLElement>(".main.weld")!.click(); b.update([{ t: "weld", k: pair.name, n: 1 }]); const w = b.el.querySelector<HTMLElement>(".weldshow")!; expect(w.textContent).toContain(pair.name); expect(w.textContent).toContain(pair.line); expect(b.el.classList.contains("welding")).toBe(true); w.click(); expect(b.el.querySelector(".weldshow")).toBeNull(); expect(b.el.classList.contains("welding")).toBe(false);
    let n = 0; const tale = { a: { a: "nailer" as WeaponId, b: null, parts: [] }, b: { a: "sawcaster" as WeaponId, b: null, parts: [] }, now: buildFor(pair.id), name: pair.name, line: pair.line, first: true }; const end = weldMoment(document.body, tale, () => n++); window.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter" })); expect(n).toBe(1); end(); expect(n).toBe(1); expect(document.querySelector(".weldshow")).toBeNull();
  });
  it("junk on a gun, a bell or a gadget is joined without it, and leaving the bench ends it", () => { const s = sim(); s.kit.parts.push("battery"); const b = new Bench(s, () => {}); document.body.append(b.el); tap(b, 0); b.el.querySelectorAll<HTMLElement>(".wt.part")[0].click(); b.el.querySelector<HTMLElement>(".main.weld")!.click(); b.update([{ t: "weld", k: "Sparking Nailer", n: 0 }]); expect(b.el.querySelector(".weldshow")).toBeNull(); });
  it("is drawn from start to end on the stage's own graphics card, calm or not, and is over in time", async () => {
    const { gl, canvas } = fakeGL(390, 844), r = new THREE.WebGLRenderer({ canvas, context: gl }), id = ids.includes(pair.id) ? pair.id : ids[0] ?? pair.id; weldShow.use(r, kit, false); if (have) { fusedGuns.know(one(id), bin); await fusedGuns.settle(); } const plain = (a: WeaponId): Build => ({ a, b: null, parts: [] });
    for (const calm of [false, true]) { let over = 0; expect(weldShow.start(plain(HYBRID[id].body), plain(HYBRID[id].with), buildFor(id), { calm, done: () => over++ })).toBe(true); let t = 0; while (weldShow.on && t < 5) { weldShow.frame(r, 1 / 30, 390, 844); t += 1 / 30; } expect(over).toBe(1); expect(t).toBeGreaterThan(WELD.end - 0.1); expect(t).toBeLessThan(WELD.end + 0.2); } weldShow.use(null as never, kit, false);
  });
  it("has a picture for every fused gun, and shows the two old ones where there is none", () => {
    for (const q of HYBRIDS) { const p = fusedPic(q.id), e = gunArt(buildFor(q.id), 50); if (p) { expect(hasPic(p)).toBe(true); expect(existsSync(join(PUB, `pic/${p}.webp`)), p).toBe(true); expect(e.querySelectorAll("img").length).toBe(1); expect(e.className).toContain("one"); } else { expect(e.querySelectorAll("img").length, q.id).toBe(2); expect(e.className).toContain("two"); } } if (have && !process.env.FUSED) for (const id of ids) expect(fusedPic(id), id).toBeTruthy(); expect(hasPic("fused_nobody_nothing")).toBe(false);
  });
});
