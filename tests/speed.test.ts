// @vitest-environment jsdom
/** What a phone is asked for: how much comes over the line before home shows, and how much is drawn and thrown away in a frame. The graphics card is a stand-in that counts, see tools/fakegl.mjs. */
import { existsSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { Blob as NodeBlob } from "node:buffer";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { gzipSync } from "node:zlib";
import * as THREE from "three";
import { afterAll, beforeAll, describe, expect, it, vi } from "vitest";
import { FLAT_STATS, type ZoneConfig } from "../src/core/contract";
import { FOE_IDS, WEAPON_IDS } from "../src/core/data";
import { newSave } from "../src/core/meta";
import { Sim } from "../src/core/sim";
import { supply, type Index } from "../src/render/bytes";
import { Crowd, loadPeople, type PeoplePack } from "../src/render/crowd";
import { gunzip } from "../src/render/inflate";
import { atHome, inStreet, LATER } from "../src/render/need";
import { loadPack, parsePack } from "../src/render/pack";
import { Stage } from "../src/render/stage";
import { QUALITY, View } from "../src/render/view";
// @ts-expect-error plain JavaScript
import { fakeGL } from "../tools/fakegl.mjs";
// @ts-expect-error plain JavaScript
import { packAll } from "../tools/pack64.mjs";

const PUB = join(__dirname, "../public/assets"), raw = (n: string) => { const b = readFileSync(join(PUB, n)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length) as ArrayBuffer; }, json = (n: string) => JSON.parse(readFileSync(join(PUB, n), "utf8"));
let out = "", sent = 0, asked: string[] = [], broken = "";
beforeAll(async () => {
  const fs = await import("node:fs"); out = mkdtempSync(join(tmpdir(), "parts")); fs.mkdirSync(join(out, "hd")); packAll(PUB, out);
  vi.stubGlobal("fetch", async (u: string) => { const f = join(out, u.replace("assets/", "")); asked.push(u); if (/\.bin$/.test(u) || !existsSync(f) || (broken && u.includes(broken))) return { ok: false, status: 404 }; const b = readFileSync(f); sent += gzipSync(b, { level: 6 }).length; return { ok: true, json: async () => JSON.parse(b.toString()) }; });
  vi.stubGlobal("Blob", NodeBlob); /* the one of jsdom has no stream() */ vi.stubGlobal("matchMedia", () => ({ matches: false, addEventListener() {} })); HTMLCanvasElement.prototype.getContext = (() => null) as never;
}, 60000);
afterAll(() => { rmSync(out, { recursive: true, force: true }); vi.unstubAllGlobals(); });
const settle = async (f: () => boolean) => { for (let i = 0; i < 400 && !f(); i++) await new Promise((r) => setTimeout(r, 10)); expect(f()).toBe(true); };

describe("the models in parts", () => {
  it("come out as they went in, with the browser's own unpacking and with ours", async () => {
    const theirs = DecompressionStream; for (const own of [false, true]) {
      if (own) vi.stubGlobal("DecompressionStream", undefined);
      for (const n of own ? ["hd/mara"] : ["kit", "people", "hd/mara"]) { const q = await supply<{ meshes: Index["meshes"] }>("assets/" + n), was = Buffer.from(raw(n + ".bin")), now = Buffer.from(q.bin), at = n === "kit" ? 20 : 28; expect(q.supply!.share()).toBe(1); expect(now.length).toBe(was.length); for (const k in q.json.meshes) { const m = q.json.meshes[k]; expect(now.compare(was, m.v, m.v + m.nv * at, m.v, m.v + m.nv * at), k).toBe(0); expect(now.compare(was, m.i, m.i + m.ni * 2, m.i, m.i + m.ni * 2), k).toBe(0); } }
      vi.stubGlobal("DecompressionStream", theirs);
    }
    const s = Buffer.from("the bell the bell the bell ".repeat(400) + Math.random()); for (const level of [0, 1, 9]) expect(Buffer.from(gunzip(gzipSync(s, { level }))).equals(s)).toBe(true);
  }, 60000);
  it("home needs under 1.5 MB of them, and is built from what it waited for", async () => {
    sent = 0; const save = newSave(3, "Me", 1e12), [kit, people] = await Promise.all([loadPack("assets/kit", ["bench"]), loadPeople("assets/people", atHome(save))]); expect(sent).toBeLessThan(1.3e6); await loadPeople("assets/hd/mara"); expect(sent).toBeLessThan(1.5e6);
    const { gl, canvas } = fakeGL(390, 844), stage = new Stage(new THREE.WebGLRenderer({ canvas, context: gl }), kit, people); asked = []; stage.set(save, null); for (const v of ["home", "gear"] as const) { stage.view(v); for (let i = 0; i < 4; i++) stage.render(0.1, 390, 844); } expect(kit.missed).toBe(false); expect(asked.filter((u) => u.includes("people."))).toEqual([]);
    // a yard that has grown says that it lacks something, and is whole once that has come
    for (const k in save.depot) save.depot[k as keyof typeof save.depot] = 10; stage.set(save, null); expect(kit.missed).toBe(true); await kit.supply!.need(kit.json.parts!.yard.n); stage.set(save, null); stage.set(save, null); expect(kit.missed).toBe(false);
  }, 60000);
  it("a street waits for its own dead and its boss, and someone alike stands in for a surprise", async () => {
    const cfg = street({ job: "boss", boss: "carousel", line: 8 }), names = inStreet(cfg); for (const n of ["mara", "drifter_a", "skitter", "carousel", "ridehorse", "survivor_c"]) expect(names).toContain(n);
    const people = await loadPeople("assets/people", names), c = new Crowd(new THREE.Group(), people, 20, { stand: true }), drawn = () => c.group.children.filter((m) => m.visible).map((m) => m.name); c.lodDist = 99;
    c.begin(0); c.add("carousel", 0, 0, 0, 0, "idle", 0, { stage: 1 }); c.add("hush", 0, 0, 0, 0, "idle", 0, { stage: 1 }); c.end(); expect(drawn()).toEqual(["carousel", "drifter_a"]); await settle(() => people.supply!.has("hush")); c.begin(0); c.add("hush", 0, 0, 0, 0, "idle", 0, { stage: 1 }); c.end(); expect(drawn()).toEqual(["hush"]);
    const all = Object.keys(people.json.meshes); for (const n of [...LATER, ...names]) expect(all).toContain(n); for (const f of FOE_IDS) if (f !== "nest") for (const n of inStreet(street({ foe: f } as never))) expect(all).toContain(n);
  }, 60000);
  it("a part that does not come is asked for again, and a later try can still bring it", async () => {
    const people = await loadPeople("assets/people", ["mara"]); broken = "people.dog"; asked = []; await expect(people.supply!.need(["dog"])).rejects.toThrow(/did not load/); expect(asked).toHaveLength(3); broken = ""; await people.supply!.need(["dog"]); expect(people.supply!.has("dog")).toBe(true);
  }, 20000);
});

function street(z: Partial<ZoneConfig["spec"]> = {}): ZoneConfig { const mate = (id: number) => ({ id, name: ["Ada", "Hugo", "Kit"][id - 1], look: (["survivor_a", "survivor_b", "survivor_c"] as const)[id - 1], trade: (["gunner", "medic", "lookout"] as const)[id - 1], lv: 5 }); return { spec: { seed: 5, biome: "oldtown", job: "power", rules: [], line: 8, mix: 1, time: 1, ...z }, ringer: "mara", weapons: ["repeater", "scattergun"], bell: "hand", gadget: "firebomb", finds: [], level: 0, xp: 0, rerolls: 1, hp: 1, stats: { ...FLAT_STATS }, foeHp: 1000, foeDmg: 0.001, ranked: false, pool: WEAPON_IDS, crew: [mate(1), mate(2), mate(3)] }; }
describe("a frame on a phone", () => {
  it("keeps to its budget with a street full of them, and makes no shader in the middle of a fight", () => {
    const { gl, canvas, n } = fakeGL(624, 1350), r = new THREE.WebGLRenderer({ canvas, context: gl }), ctx = new Proxy({}, { get: (_t, k) => (/create\w+Gradient/.test(String(k)) ? () => ({ addColorStop() {} }) : k === "measureText" ? () => ({ width: 1 }) : /ImageData/.test(String(k)) ? (a: number, b: number, w = a, h = b) => ({ data: new Uint8ClampedArray(w * h * 4), width: w, height: h }) : () => {}), set: () => true });
    const people: PeoplePack = { json: json("people.json"), bin: raw("people.bin") }, view = new View(r, parsePack(json("kit.json"), raw("kit.bin")), people, QUALITY.medium, { make: (width, height) => ({ width, height, getContext: () => ctx }) as never, tex: () => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return t; } }); view.resize(390, 844);
    for (const [dead, draws, tris] of [[0, 60, 330e3], [100, 75, 400e3], [220, 80, 520e3]]) {
      const s = new Sim(street()); view.setZone(s); let k = 0; const made = n.compiled, D: number[] = [], T: number[] = [], S: number[] = [];
      for (let i = 0; i < 60; i++) { s.hp = s.maxHp; for (let g = 0; s.foes.length < dead && g < 40; g++, k++) { const a = k * 2.4, d = 2.6 + Math.sqrt(k % dead) * 0.72, q = s.landing(s.x + Math.cos(a) * d, s.y + Math.sin(a) * d * 1.2); s.addFoe((["drifter", "skitter", "gob", "slab", "blister", "crier", "low"] as const)[k % 7], q.x, q.y, 3); } s.step({ dir: 0, mag: 1, b: 128, aim: (i * 3) & 255, dist: 40, pick: s.held ? 5 : 0 } as never); view.consume(s.ev, s); n.draws = n.tris = n.sent = 0; view.render(s, 1, 1 / 30); if (i > 20) { D.push(n.draws); T.push(n.tris); S.push(n.sent); } }
      const mid = (L: number[]) => L.sort((a, b) => a - b)[L.length >> 1]; expect(mid(D), `draws, ${dead}`).toBeLessThan(draws); expect(mid(T), `triangles, ${dead}`).toBeLessThan(tris); expect(mid(S), `bytes, ${dead}`).toBeLessThan(48e3); expect(n.compiled, `shaders, ${dead}`).toBe(made);
    }
  }, 60000);
  it("what is left out is out of sight: whoever stands in the picture is drawn, upright and sideways", () => {
    const { gl, canvas } = fakeGL(400, 400), r = new THREE.WebGLRenderer({ canvas, context: gl }), people: PeoplePack = { json: json("people.json"), bin: raw("people.bin") }, view = new View(r, parsePack(json("kit.json"), raw("kit.bin")), people, QUALITY.medium, { make: (width, height) => ({ width, height, getContext: () => new Proxy({}, { get: (_t, k) => (/create\w+Gradient/.test(String(k)) ? () => ({ addColorStop() {} }) : k === "measureText" ? () => ({ width: 1 }) : /ImageData/.test(String(k)) ? (a: number, b: number, w = a, h = b) => ({ data: new Uint8ClampedArray(w * h * 4), width: w, height: h }) : () => {}), set: () => true }) }) as never, tex: () => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return t; } });
    for (const [w, h] of [[390, 844], [844, 390]]) { view.resize(w, h); const s = new Sim(street()); view.setZone(s); s.foes.length = 0; s.crew.length = 0; for (let i = 0; i < 150; i++) s.addFoe("drifter", s.x + ((i % 15) - 7) * 2.2, s.y + (Math.floor(i / 15) - 5) * 2.6, 0); for (const f of s.foes) { f.px = f.x; f.py = f.y; } const seen = new Set<string>(), add = view.crowd.add.bind(view.crowd); view.crowd.add = ((k: string, x: number, y: number, z: number, ...a: never[]) => { seen.add(`${x.toFixed(2)},${z.toFixed(2)}`); (add as (...q: unknown[]) => void)(k, x, y, z, ...a); }) as never; view.render(s, 1, 1 / 60); view.crowd.add = add as never; let inside = 0; for (const f of s.foes) { const at = [0, 1.7].map((y) => view.project(f.x, f.y, y)); if (at.some((p) => p.x > 0 && p.y > 0 && p.x < w && p.y < h)) { inside++; expect(seen.has(`${f.x.toFixed(2)},${f.y.toFixed(2)}`), `${w}x${h} ${f.x - s.x},${f.y - s.y}`).toBe(true); } } expect(inside).toBeGreaterThan(20); expect(seen.size).toBeLessThan(s.foes.length); }
  }, 60000);
});
