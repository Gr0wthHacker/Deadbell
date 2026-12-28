import fs from "node:fs";
import { describe, expect, it } from "vitest";
import * as THREE from "three";
import { WEAPON_IDS } from "../src/core/data";
import { EARN, give, LOOK, LOOKS, LORDS, NIGHT_GOAL, owns, payEarned, scrapFor, wear } from "../src/core/looks";
import { newSave, loadSave } from "../src/core/meta";
import { bodyOf } from "../src/render/bodies";
import { BELL_RING, bellSkin } from "../src/render/bells";
import { Crowd, type PeoplePack } from "../src/render/crowd";
import { dressAs, skinTram } from "../src/render/dress";
import { Fx, Glows } from "../src/render/fx";
import { ENTER, LordFx, lordSound } from "../src/render/lordfx";
import { lordGun } from "../src/render/lordkit";
import { LORD_SETS, lordKit, lordU, runeTexture, setOf, TONES } from "../src/render/lordmat";
import { suit } from "../src/render/lords";
import { parsePack } from "../src/render/pack";
import { hasPic } from "../src/ui/pics";

const A = "public/assets/", bin = (n: string) => { const b = fs.readFileSync(A + n); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length) as ArrayBuffer; }, json = (n: string) => JSON.parse(fs.readFileSync(A + n, "utf8"));
const people: PeoplePack = { json: json("people.json"), bin: bin("people.bin") }, kit = parsePack(json("kit.json"), bin("kit.bin")), cast = ["mara", "wren", "odell", "ash", "juno", "bram", "tilda", "hollis", "vesper", "cass"].filter((w) => people.json.meshes[w]);
/** hue from 0 to 1 and how strong the color is */
const hue = (h: number) => { const [r, g, b] = [16, 8, 0].map((k) => ((h >> k) & 255) / 255), M = Math.max(r, g, b), c = M - Math.min(r, g, b), q = !c ? 0 : M === r ? ((g - b) / c + 6) % 6 : M === g ? (b - r) / c + 2 : (r - g) / c + 4; return { h: q / 6, c }; };

describe("Lord sets", () => {
  it("the sets of the store and of the renderer are the same, four pieces each, all with a picture", () => {
    expect([...LORDS]).toEqual([...LORD_SETS]); for (const s of LORDS) { const L = LOOKS.filter((l) => l.set === s); expect(L.map((l) => l.id)).toEqual([`lord_${s}`, `gun_${s}`, `bell_${s}`, `tram_${s}`]); for (const l of L) { expect(setOf(l.id)).toBe(s); const p = l.kind === "outfit" ? `ringer_${l.id}` : l.id; expect(hasPic(p), p).toBe(true); expect(fs.existsSync(`${A}pic/${p}.webp`), p).toBe(true); } } expect(setOf("bell_ship")).toBe(""); expect(setOf("mara_harbor")).toBe(""); expect(setOf(undefined)).toBe("");
  });
  it("every suit fits every Ringer: sound mesh, sane size, about 16,000 triangles and far fewer on slow phones", () => {
    for (const who of cast) for (const s of LORD_SETS) {
      const id = `${s} on ${who}`, d = dressAs(people, who, { wear: `lord_${s}` })!, m = d.m, jo = new Uint8Array(d.bin, m.v + m.nv * 20, m.nv * 4), we = new Uint8Array(d.bin, m.v + m.nv * 24, m.nv * 4), ix = new Uint16Array(d.bin, m.i, m.ni), B = bodyOf(who); expect(m.ni / 3, id).toBeLessThan(20500); expect(m.nv, id).toBeLessThan(40000); expect([...m.min, ...m.max].every((v) => Number.isFinite(v) && Math.abs(v) < 3.2), id).toBe(true); expect(m.min[1], id).toBeGreaterThan(-0.03); expect(m.max[1], id).toBeGreaterThan(B.head.top); expect(m.max[0], id).toBeGreaterThan(B.shoulder); expect(m.max[0], id).toBeLessThan(B.shoulder + 0.62);
      let bad = 0, cape = 0; for (let i = 0; i < m.nv; i++) { if (Math.abs(we[i * 4] + we[i * 4 + 1] + we[i * 4 + 2] - 255) > 1) bad++; for (let k = 0; k < 3; k++) if (jo[i * 4 + k] > 16) bad++; if (jo[i * 4 + 3] === 21) cape++; } expect(bad, id).toBe(0); expect(cape, id).toBeGreaterThan(200); expect(ix.reduce((a, b) => Math.max(a, b), 0), id).toBeLessThan(m.nv);
      const lite = suit(s, who, people.json.meshes[who].joints!, true).tris; expect(lite, id).toBeLessThan(8000); expect(lite, id).toBeLessThan(suit(s, who, people.json.meshes[who].joints!).tris * 0.62);
    }
  }, 60000);
  it("one draw call for the player, whoever wears it and over padded clothes, and one set of shaders for a set", () => {
    const c = new Crowd(new THREE.Group(), people, 20), go = (n: string, o: object) => { c.begin(0); c.add(n, 0, 0, 0, 0, "idle", 0, o); c.end(); return c.group.children.filter((m) => m.visible) as THREE.Mesh[]; };
    const a = go("wren", { wear: "lord_storm" }), b = go("odell", { wear: "lord_storm", pad: { coat: true, boots: true } }); expect(a).toHaveLength(1); expect(b).toHaveLength(1); expect(a[0].material).toBe(b[0].material); expect(go("mara", { wear: "lord_nope" })[0].name).toBe("mara"); expect(dressAs(people, "survivor_a", { wear: "lord_ember" })).toBeNull(); expect(c.ready("ash", "lord_dawn")).toBe(true); c.dispose();
  });
  it("a finish repaints every gun without touching the kit's own, and adds one small mark", () => {
    for (const w of WEAPON_IDS) { if (!kit.has(w)) continue; const g = kit.geometry(w), was = Array.from(g.getAttribute("color").array).join(); for (const s of LORD_SETS) { const f = lordGun(g, `gun_${s}`), n = f.index!.count / 3 - g.index!.count / 3; expect(n, w).toBeGreaterThan(20); expect(n, w).toBeLessThan(700); expect(f.getAttribute("rune").count).toBe(f.getAttribute("position").count); expect(f.name).toBe(g.name); f.dispose(); } expect(Array.from(g.getAttribute("color").array).join()).toBe(was); } expect(lordGun(kit.geometry("nailer"), "")).toBe(kit.geometry("nailer")); expect(lordKit("ember")).toBe(lordKit("ember")); expect(lordKit("ember")).not.toBe(lordKit("tide"));
  });
  it("bells and trams carry signs", () => { for (const s of LORD_SETS) { const rows = (g: THREE.BufferGeometry) => { const r = g.getAttribute("rune").array; let n = 0; for (let i = 2; i < r.length; i += 3) if (r[i] === 22 || r[i] === 24) n++; return n; }; expect(rows(bellSkin(`bell_${s}`)!), s).toBeGreaterThan(20); expect(rows(skinTram(kit.geometry("tram"), `tram_${s}`)), s).toBeGreaterThan(20); } });
  it("light on the ground stays clear of the colors that warn", () => {
    // red to amber, and the yellow green of acid, whenever they are strong
    for (const s of LORD_SETS) { const g = hue(TONES[s].ground), r = hue(BELL_RING[`bell_${s}`]); expect(g.c > 0.35 && (g.h < 0.13 || g.h > 0.93), `${s} ground`).toBe(false); expect(g.c > 0.3 && g.h > 0.17 && g.h < 0.32, `${s} ground`).toBe(false); expect(r.c > 0.3 && r.h > 0.17 && r.h < 0.32, `${s} ring`).toBe(false); } expect(new Set(LORD_SETS.map((s) => TONES[s].hue)).size).toBe(6);
  });
  it("the signs are different for each set and for each letter", () => { const t = runeTexture(), d = t.image.data as Uint8Array, W = t.image.width, seen = new Set<string>(); for (let s = 0; s < 6; s++) for (let g = 0; g < 16; g++) { let k = "", ink = 0; for (let y = 0; y < 48; y += 2) for (let x = 0; x < 32; x += 2) { const v = d[((s * 48 + y) * W + g * 32 + x) * 2]; k += v > 128 ? 1 : 0; ink += v > 128 ? 1 : 0; } expect(ink).toBeGreaterThan(8); seen.add(k); } expect(seen.size).toBeGreaterThan(84); });
});

describe("Lord effects", () => {
  const rig = () => { const S = new THREE.Group(), fx = new Fx(S), g = new Glows(S), L = new LordFx(S, fx, g); let born = 0; for (const k of ["p", "beam", "ring", "stain"] as const) { const f = (fx[k] as (...a: never[]) => void).bind(fx); (fx as unknown as Record<string, unknown>)[k] = (...a: never[]) => { born++; f(...a); }; } const run = (from: number, sec: number, o: Partial<Parameters<LordFx["frame"]>[0]> = {}) => { const was = born; for (let i = 0; i < sec * 60; i++) { const t = from + i / 60; g.begin(); L.frame({ t, dt: 1 / 60, x: (o.vx ?? 0) * t, z: 0, yaw: Math.PI / 2, h: 1.5, vx: 0, vz: 0, foes: 0, ...o }); g.end(); } return born - was; }; return { S, L, run, n: () => born }; };
  it("adds one draw call at most, and none without a Lord's armor", () => { const { S, L, run } = rig(), base = S.children.length; expect(base).toBe(3); run(0, 1); expect(S.children[2].visible).toBe(false); L.wear("lord_tide"); run(0, 2); expect(S.children).toHaveLength(base); expect(S.children[2].visible).toBe(true); L.wear("mara_harbor"); expect(L.set).toBe(""); expect(S.children[2].visible).toBe(false); });
  it("an arrival lasts a second and a half and then leaves the armor lit", () => { for (const s of LORD_SETS) { const { L, run } = rig(); L.wear(`lord_${s}`); expect(L.enter(0)).toBe(true); run(0, 0.3); expect(lordU.uRise.value).toBeLessThan(0.6); expect(run(0.3, ENTER)).toBeGreaterThan(20); expect(lordU.uRise.value).toBe(1); expect(ENTER).toBeLessThanOrEqual(1.5); } });
  it("reduced effects keep the look and drop everything that pulses, sparks or arrives", () => { const { L, run, n } = rig(); L.calm = true; L.wear("lord_storm"); expect(L.enter(0)).toBe(false); expect(run(0, 2, { vx: 4.6 })).toBe(0); L.dash(0, 0, 0); L.finish(0, 0, 2); L.toll(2, 0, 0, 8); expect(n()).toBe(0); expect(lordU.uLive.value).toBe(0); expect(lordU.uRise.value).toBe(1); });
  it("dims and thins out when many are near", () => { const { L, run } = rig(); L.wear("lord_ember"); const few = run(0, 4, { vx: 4 }), lit = lordU.uLit.value; run(4, 2, { vx: 4, foes: 60 }); const many = run(6, 4, { vx: 4, foes: 60 }); expect(lit).toBeGreaterThan(0.95); expect(lordU.uLit.value).toBeLessThan(0.5); expect(many).toBeLessThan(few * 0.75); });
  it("the cape swings back on the run, keeps within bounds in the wildest turns, and comes to rest", () => { const { L, run } = rig(); L.wear("lord_dawn"); run(0, 2, { vx: 4.6 }); expect(lordU.uSway.value.x).toBeGreaterThan(0.3); for (let i = 0; i < 40; i++) { run(3 + i, 0.05, { yaw: i * 2.4, vx: 9 * (i % 2 ? 1 : -1), dash: i % 3 === 0 }); const q = lordU.uSway.value; expect([q.x, q.y, q.z, q.w].every((v) => Number.isFinite(v) && Math.abs(v) <= 1.1)).toBe(true); } run(50, 4); expect(Math.abs(lordU.uSway.value.x)).toBeLessThan(0.05); expect(Math.abs(lordU.uSway.value.y)).toBeLessThan(0.05); });
  it("every arrival has a sound of its own", () => { const heard = LORD_SETS.map((s) => { let k = ""; const f = (o: object) => { k += JSON.stringify(o); }; lordSound({ tone: f, gust: f }, s); return k; }); expect(new Set(heard).size).toBe(6); expect(heard.every((k) => k.length > 60)).toBe(true); });
});

describe("what is earned", () => {
  it("two sets are never sold, for money or scrap", () => { const E = LOOKS.filter((l) => l.earn); expect([...new Set(E.map((l) => l.set))]).toEqual(["dawn", "hollow"]); for (const l of E) { expect(l.cents).toBeUndefined(); expect(scrapFor(l)).toBe(0); expect(EARN[l.earn!]).toBeTruthy(); } });
  it("line 25 brings the Dawn Lord and a long enough night the Hollow Lord, once, all four pieces", () => {
    const s = newSave(1, "Me"); expect(payEarned(s)).toEqual([]); s.lineOpen = 25; expect(payEarned(s)).toEqual([]); expect(EARN.line.at!(s)).toEqual([24, 25]); s.lineOpen = 26; expect(payEarned(s)).toEqual(["dawn"]); expect(payEarned(s)).toEqual([]); for (const k of ["lord", "gun", "bell", "tram"]) expect(owns(s, `${k}_dawn`)).toBe(true);
    s.stats.bestNight = NIGHT_GOAL - 1; expect(payEarned(s)).toEqual([]); expect(EARN.night.at!(s)).toEqual([11, 12]); s.stats.bestNight = NIGHT_GOAL; expect(payEarned(s)).toEqual(["hollow"]); expect(owns(s, "tram_hollow")).toBe(true);
  });
  it("a save from before gets what it already earned when it is read, and can wear it on anyone", () => { const s = newSave(1, "Me"); s.lineOpen = 28; delete (s.stats as Partial<typeof s.stats>).bestNight; const r = loadSave(JSON.stringify(s))!; expect(r.stats.bestNight).toBe(0); expect(owns(r, "lord_dawn")).toBe(true); expect(owns(r, "lord_hollow")).toBe(false); expect(r.settings.reduced).toBe(false); expect(wear(r, "lord_dawn@wren", true)).toBe(""); expect(r.cosmetics.outfit.wren).toBe("lord_dawn"); give(r, "gun_ember"); expect(wear(r, "gun_ember", true)).toBe(""); expect(LOOK[r.cosmetics.gun!].set).toBe("ember"); });
});
