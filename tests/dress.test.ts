import fs from "node:fs";
import { describe, expect, it } from "vitest";
import * as THREE from "three";
import { LOOKS, PACK } from "../src/core/looks";
import { newSave } from "../src/core/meta";
import { BODIES } from "../src/render/bodies";
import { BELL_RING, BELL_SKINS, bellSkin, RIBBON, RING, ringOf } from "../src/render/bells";
import { Crowd, type PeoplePack } from "../src/render/crowd";
import { dress, dressAs, dressOne, skinTram, TRAMS, wearKey, worn } from "../src/render/dress";
import { OUTFITS } from "../src/render/outfits";
import { parsePack } from "../src/render/pack";
import { TRADE_IDS } from "../src/core/people";
import { shownOf } from "../src/render/stage_fit";
import { hallRoom } from "../src/render/stage_sets";
import { Trail, TRAILS } from "../src/render/trail";
import { hasPic } from "../src/ui/pics";

const A = "public/assets/", bin = (n: string) => { const b = fs.readFileSync(A + n); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length) as ArrayBuffer; }, json = (n: string) => JSON.parse(fs.readFileSync(A + n, "utf8"));
const people: PeoplePack = { json: json("people.json"), bin: bin("people.bin") }, kit = parsePack(json("kit.json"), bin("kit.bin")), ids = (k: string) => LOOKS.filter((l) => l.kind === k).map((l) => l.id);
/** what is drawn: the name of each mesh with someone in it */
const drawn = (c: Crowd) => c.group.children.filter((m) => m.visible).map((m) => m.name);

describe("looks in 3D", () => {
  it("every outfit has a mesh that moves with the Ringer's own bones and stays small", () => {
    for (const id of ids("outfit").filter((q) => !q.startsWith("lord_"))) {
      const o = OUTFITS[id], d = dressOne(people, id); expect(o, id).toBeTruthy(); expect(d, id).toBeTruthy(); const m = d!.m, base = people.json.meshes[o.ringer]; expect(id.startsWith(o.ringer + "_")).toBe(true);
      expect(m.ni / 3, id).toBeLessThan(14500); expect(m.nv, id).toBeLessThan(12500); expect(m.nv).toBeGreaterThanOrEqual(base.nv); const ix = new Uint16Array(d!.bin, m.i, m.ni); expect(ix.reduce((a, b) => Math.max(a, b), 0)).toBeLessThan(m.nv); const jo = new Uint8Array(d!.bin, m.v + m.nv * 20, m.nv * 4); expect(jo.reduce((a, b) => Math.max(a, b), 0)).toBeLessThan(17);
    }
  });
  it("wearing nothing, or something that isn't there, gives the usual look", () => {
    expect(worn(newSave(1, "Me"))).toEqual([]); expect(dress(people, [])).toBe(people); expect(dress(people, ["mara_nope"])).toBe(people); expect(dressOne(people, "mara_nope")).toBeNull();
    const c = new Crowd(new THREE.Group(), people, 20), go = (n: string, wear?: string) => { c.begin(0); c.add(n, 0, 0, 0, 0, "idle", 0, { wear }); c.end(); return drawn(c); };
    expect(go("mara")).toEqual(["mara"]); expect(go("mara", "")).toEqual(["mara"]); expect(go("mara", "mara_nope")).toEqual(["mara"]); expect(go("mara", "wren_frost")).toEqual(["mara"]); expect(c.outfits).toBe(0); expect(go("mara", "mara_harbor")).toEqual(["mara_harbor"]); expect(go("wren", "mara_harbor")).toEqual(["wren"]);
    // two people of one name on the same street: only the one who wears it changes
    c.begin(0); c.add("mara", 0, 0, 0, 0, "idle", 0, { wear: "mara_harbor" }); c.add("mara", 1, 0, 0, 0, "idle", 0); c.end(); expect(drawn(c).sort()).toEqual(["mara", "mara_harbor"]); expect(c.outfits).toBe(1); c.dispose();
  });
  it("padded clothes go over every Ringer and every outfit, and hide what lies under them", () => {
    const sound = (d: NonNullable<ReturnType<typeof dressAs>>, id: string) => { const m = d.m, ix = new Uint16Array(d.bin, m.i, m.ni), we = new Uint8Array(d.bin, m.v + m.nv * 24, m.nv * 4), jo = new Uint8Array(d.bin, m.v + m.nv * 20, m.nv * 4); expect([...m.min, ...m.max].every((v) => Math.abs(v) < 3), id).toBe(true); expect(ix.reduce((a, b) => Math.max(a, b), 0), id).toBeLessThan(m.nv); let bad = 0; for (let i = 0; i < m.nv; i++) { if (Math.abs(we[i * 4] + we[i * 4 + 1] + we[i * 4 + 2] - 255) > 1) bad++; for (let k = 0; k < 3; k++) if (jo[i * 4 + k] > 16) bad++; } expect(bad, id).toBe(0); };
    for (const who of Object.keys(BODIES)) for (const wear of ["", ...Object.keys(OUTFITS).filter((k) => OUTFITS[k].ringer === who)]) { const id = who + wear, coat = dressAs(people, who, { wear, pad: { coat: true } })!, all = dressAs(people, who, { wear, pad: { coat: true, boots: true } })!, boots = dressAs(people, who, { wear, pad: { boots: true } })!; for (const d of [coat, all, boots]) sound(d, id); expect(all.m.ni / 3, id).toBeLessThan(18000); expect(all.m.nv, id).toBeLessThan(15000); const bare = dressAs(people, who, { wear, pad: { coat: true, boots: true, only: true } })!; expect(bare.m.ni, id).toBeGreaterThan(9000); expect(bare.m.ni, id).toBeLessThan(all.m.ni); expect(all.m.ni - bare.m.ni, id).toBeLessThan(people.json.meshes[who].ni + 6000); }
    for (const who of ["survivor_a", "survivor_b"]) for (const trade of TRADE_IDS) { const d = dressAs(people, who, { trade })!; sound(d, who + trade); expect(d.m.ni / 3, who + trade).toBeLessThan(9000); expect(dressAs(people, "mara", { trade })).toBeNull(); }
    expect(dressAs(people, "mara", { pad: {} })).toBeNull(); expect(dressAs(people, "survivor_a", { trade: "toString" })).toBeNull(); expect(wearKey({ pad: { coat: false, boots: false } })).toBe("");
    // one draw call, whatever is worn, and people of different trades side by side
    const c = new Crowd(new THREE.Group(), people, 20); c.begin(0); c.add("mara", 0, 0, 0, 0, "idle", 0, { wear: "mara_harbor", pad: { coat: true, boots: true } }); c.add("survivor_a", 1, 0, 0, 0, "idle", 0, { trade: "medic" }); c.add("survivor_a", 2, 0, 0, 0, "idle", 0); c.end(); expect(drawn(c)).toHaveLength(3); c.dispose();
  });
  it("outfits not drawn for a while are let go", () => {
    const c = new Crowd(new THREE.Group(), people, 20), all = Object.keys(OUTFITS); for (const id of all) for (let i = 0; i < 130; i++) { c.begin(0); c.add(OUTFITS[id].ringer, 0, 0, 0, 0, "idle", 0, { wear: id }); c.end(); } expect(c.outfits).toBeLessThanOrEqual(7); expect(c.ready(OUTFITS[all[0]].ringer, all[0])).toBe(true); c.dispose();
  });
  it("every bell skin has a shape of a bell's size, a ring color of its own and a ribbon that takes the kind's color", () => {
    expect([...BELL_SKINS].sort()).toEqual(ids("bell").sort()); expect(bellSkin("bell_hand")).toBeNull(); expect(bellSkin("")).toBeNull(); expect(ringOf("")).toBe(RING); expect(new Set(Object.values(BELL_RING)).size).toBe(BELL_SKINS.length); expect(Object.values(RIBBON)).toHaveLength(4);
    for (const id of BELL_SKINS) { const g = bellSkin(id)!, b = g.boundingBox!; expect(g.index!.count / 3, id).toBeLessThan(6500); expect(b.max.y, id).toBeGreaterThan(0.3); expect(b.max.y, id).toBeLessThan(0.42); expect(b.min.y, id).toBeGreaterThan(-0.03); expect(Math.max(b.max.x, -b.min.x, b.max.z, -b.min.z), id).toBeLessThan(0.22); expect((g.getAttribute("mat").array as Uint8Array).some((v, i) => i % 4 === 3 && v > 200), id).toBe(true); expect(ringOf(id)).toBe(BELL_RING[id]); }
  });
  it("every tram has its paint, and the kit's own tram stays as it was", () => {
    const g = kit.geometry("tram"), was = Array.from((g.getAttribute("color").array as Uint8Array).slice(0, 4000)), n = g.index!.count / 3; expect(Object.keys(TRAMS).sort()).toEqual(ids("tram").sort()); expect(skinTram(g, "")).toBe(g); expect(skinTram(g, "tram_nope")).toBe(g);
    for (const id of ids("tram")) { const p = skinTram(g, id), a = p.getAttribute("color").array as Uint8Array, b = g.getAttribute("color").array; let q = 0; for (let i = 0; i < b.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 24) q++; expect(q / (b.length / 4), id).toBeGreaterThan(0.3); expect(p.index!.count / 3, id).toBeLessThan(n + (LOOKS.find((l) => l.id === id)!.tier ? 9500 : 7000)); expect(p.getAttribute("position").count).toBeLessThan(65536); }
    expect(Array.from((g.getAttribute("color").array as Uint8Array).slice(0, 4000))).toEqual(was);
  });
  it("every trail leaves few pieces, only while walking, and none when switched off", () => {
    expect(Object.keys(TRAILS).sort()).toEqual(ids("trail").sort()); const live = (t: Trail, now: number) => { const a = (t.mesh.geometry.getAttribute("aT") as THREE.BufferAttribute).array; let n = 0; for (let i = 0; i < a.length; i += 2) if (now >= a[i] && now < a[i] + a[i + 1]) n++; return n; };
    for (const id of ids("trail")) { const t = new Trail(new THREE.Group()); t.set(id); let most = 0; const walk = (on: boolean) => { for (let i = 0; i < 120; i++) { const s = i / 30; t.walk(s * 4.8, 0, s, on); t.tick(s); most = Math.max(most, live(t, s)); } }; walk(false); expect(most, id).toBe(0); t.clear(); walk(true); expect(most, id).toBeGreaterThan(1); expect(most, id).toBeLessThan(32); t.clear(); most = 0; t.k = 0; walk(true); expect(most, id).toBe(0); t.dispose(); }
    const t = new Trail(new THREE.Group()); t.set("trail_nope"); t.walk(0, 0, 0, true); t.walk(1, 0, 1, true); t.tick(1); expect(t.mesh.visible).toBe(false);
  });
  it("each dressed hall room has more in it, and only that room changes", () => {
    const mat = new THREE.MeshBasicMaterial(), n = (id: "armory" | "library", lv: number, d: string[]) => hallRoom(kit, id, lv, mat, d).mesh.geometry.index!.count / 3; for (const l of LOOKS.filter((q) => q.kind === "decor")) for (const lv of [0, 6]) { const r = l.room as "armory" | "library", o = r === "armory" ? "library" : "armory", plain = n(r, lv, []); expect(n(r, lv, [l.id]), l.id).toBeGreaterThan(plain + 500); expect(n(r, lv, [l.id])).toBeLessThan(plain + 9500); expect(n(o, lv, [l.id])).toBe(n(o, lv, [])); }
  });
  it("the fitting room knows what to show for any id", () => {
    for (const l of LOOKS) { const s = shownOf(l.id, "ash", 0); expect(s.kind).toBe(l.kind); expect(s.ringer).toBe((l.kind === "outfit" && l.ringer) || "ash"); } expect(shownOf("nope", "wren", 0)).toMatchObject({ kind: "none", ringer: "wren" }); expect(PACK.filter((x) => OUTFITS[x])).toHaveLength(4);
  });
  it("there is a picture for every bell, tram, trail and room", () => { for (const l of LOOKS) if (["bell", "tram", "trail", "decor", "gun"].includes(l.kind)) { expect(hasPic(l.id), l.id).toBe(true); expect(fs.existsSync(`${A}pic/${l.id}.webp`), l.id).toBe(true); } });
});
