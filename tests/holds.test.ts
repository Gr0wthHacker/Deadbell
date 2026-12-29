import fs from "node:fs";
import { describe, expect, it } from "vitest";
import * as THREE from "three";
import { RINGER_IDS, WEAPON_IDS, WEAPONS, type WeaponId } from "../src/core/data";
import { B } from "../src/core/contract";
import { Sim } from "../src/core/sim";
import { NO_INPUT } from "../src/core/replay";
import { BEATS, beatsIn, rackAt } from "../src/play/beats";
import { HOLDS, Rig, rigIn, type RigIn } from "../src/render/holds";
import { bodyOf } from "../src/render/bodies";
import { Crowd } from "../src/render/crowd";
import { FusedStore, Motion, type Fused } from "../src/render/fused";
import { parsePack } from "../src/render/pack";
import { setup } from "./play_kit";

const json = JSON.parse(fs.readFileSync("public/assets/people.json", "utf8")), joints = (k: string) => json.meshes[k].joints as number[][];
const go = (r: Rig, i: RigIn, secs: number, each?: (t: number) => void) => { for (let k = 0; k < secs * 60; k++) { i.dt = 1 / 60; i.t += i.dt; i.x += i.vx * i.dt; i.z += i.vz * i.dt; each?.(k / 60); r.step(i); } };
const finite = (r: Rig) => r.rows.every(Number.isFinite) && r.gun.elements.every(Number.isFinite);

describe("the table of beats", () => {
  it("covers every weapon, in order, inside the reload and between two shots", () => {
    for (const id of WEAPON_IDS) {
      const q = BEATS[id]; expect(q.fire).toBe(0); expect(q.reload.length).toBeGreaterThan(1); let at = 0; for (const b of q.reload) { expect(b.at).toBeGreaterThan(at); expect(b.at).toBeLessThan(0.97); at = b.at; }
      if (q.rack !== undefined) expect(q.rack).toBeLessThan((1 / WEAPONS[id].rate) * 0.7); expect(q.throw.let).toBeLessThan(0.12); expect(beatsIn(id, 0, 1).length).toBe(q.reload.length); expect(rackAt(id, WEAPONS[id].rate * 9)).toBe(-1);
    }
    expect(BEATS.whip.swing!.hit).toBeLessThan(0.15); expect(BEATS.tramdoor.swing!.hit).toBeLessThan(0.15);
  });
});

describe("hands on the gun", () => {
  it("all ten hold all twenty with the palms where they belong, standing, aiming, walking and running", () => {
    let worst = 0, who = ""; const all: number[] = [];
    for (const n of RINGER_IDS) for (const g of WEAPON_IDS) {
      const r = new Rig(joints(n), n), i = rigIn(); i.gun = g; const see = (what: string) => { expect(finite(r), `${n} ${g} ${what}`).toBe(true); for (const m of [r.missL, r.missR]) if (m >= 0) { all.push(m); if (m > worst) { worst = m; who = `${n} ${g} ${what}`; } } };
      go(r, i, 0.6); see("stands"); i.aiming = true; i.twist = 0.5; go(r, i, 0.6); see("aims"); i.twist = -1.1; go(r, i, 0.4); see("aims far round"); i.twist = 0; i.vz = 4.8; go(r, i, 0.9, () => see("runs and aims")); i.aiming = false; go(r, i, 0.6); go(r, i, 0.6, () => see("runs")); i.vz = 2.4; i.sneak = true; go(r, i, 0.6); go(r, i, 0.7, () => see("sneaks")); i.vz = 0; i.sneak = false; i.aiming = true; go(r, i, 0.5); for (let k = 0; k < 4; k++) { i.shots++; go(r, i, 0.3, () => see("fires")); }
    }
    all.sort((a, b) => a - b); console.log(`palm to grip over 20 x 10: worst ${(worst * 100).toFixed(2)} cm (${who}), 99 in 100 under ${(all[Math.floor(all.length * 0.99)] * 100).toFixed(2)} cm`); expect(worst).toBeLessThan(0.02);
  });
  it("whoever aims a gun with sights has an eye on them and the stock in the shoulder", () => {
    const with_ = WEAPON_IDS.filter((g) => HOLDS[g].sight); expect(with_.length).toBeGreaterThan(4); let off = 0, high = 0;
    for (const n of RINGER_IDS) for (const g of with_) for (const twist of [0, 0.7, -0.7]) {
      const J = joints(n), r = new Rig(J, n), i = rigIn(), h = HOLDS[g], b = bodyOf(n); i.gun = g; i.aiming = true; i.twist = twist; go(r, i, 1); const m = r.gun.elements, d = r.rows, at = (p: readonly number[]) => [0, 1, 2].map((q) => m[q] * p[0] + m[4 + q] * p[1] + m[8 + q] * p[2] + m[12 + q]), on = (k: number, v: readonly number[]) => [0, 1, 2].map((q) => d[k * 12 + q * 4] * v[0] + d[k * 12 + q * 4 + 1] * v[1] + d[k * 12 + q * 4 + 2] * v[2] + d[k * 12 + q * 4 + 3]);
      const eye = on(4, [-b.head.w * 0.33, b.head.y, b.head.z + b.head.d * 0.9]), s = at(h.sight!), L = Math.hypot(m[8], m[9], m[10]), f = [m[8] / L, m[9] / L, m[10] / L], v = s.map((q, k) => q - eye[k]), along = v[0] * f[0] + v[1] * f[1] + v[2] * f[2]; expect(along, `${n} ${g}`).toBeGreaterThan(0); off = Math.max(off, Math.hypot(...v.map((q, k) => q - f[k] * along)));
      if (h.butt) { const p = at(h.butt), q = on(8, J[8]); high = Math.max(high, Math.abs(p[1] - q[1])); }
    }
    console.log(`eye to the line of the sights: at most ${(off * 100).toFixed(1)} cm; stock above or below the shoulder joint: at most ${(high * 100).toFixed(1)} cm`); expect(off).toBeLessThan(0.11); expect(high).toBeLessThan(0.14);
  });
  it("reloads for every weapon keep the right hand on, and take the left one away and back", () => {
    for (const g of WEAPON_IDS) for (const n of ["mara", "bram", "tilda"]) {
      const r = new Rig(joints(n), n), i = rigIn(); i.gun = g; i.aiming = true; go(r, i, 0.6); const T = WEAPONS[g].reload; let brought = 0, k0 = i.t; i.aiming = false; go(r, i, T, () => { i.reload = Math.min(0.999, (i.t - k0) / T); if (r.holding) brought++; expect(finite(r)).toBe(true); expect(r.missR).toBeLessThan(0.02); }); if (HOLDS[g].item) expect(brought, g).toBeGreaterThan(3); i.reload = -1; i.aiming = true; go(r, i, 0.6); expect(Math.max(r.missL, r.missR), `${n} ${g} after`).toBeLessThan(0.02);
    }
  });
});

/** the fused guns that are there, from public/assets or from FUSED */
const PACK = process.env.FUSED ?? "public/assets/fused", store = new FusedStore(), whole = (f: string) => { const b = fs.readFileSync(f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length) as ArrayBuffer; };
async function fusedAll(): Promise<Fused[]> { if (!fs.existsSync(`${PACK}.json`)) return []; const j = JSON.parse(fs.readFileSync(`${PACK}.json`, "utf8")), bin = whole(`${PACK}.bin`), out: Fused[] = []; for (const id in j.guns) { store.know({ meshes: j.meshes, guns: { [id]: j.guns[id] } }, bin); await store.settle(); out.push(store.get(id)!); } return out; }
describe("hands on two guns in one", () => {
  it("both palms are where that gun has its grips, for all ten, aiming, standing, running and reloading, and nothing of it goes through a face", async () => {
    const guns = await fusedAll(), kit = parsePack(JSON.parse(fs.readFileSync("public/assets/kit.json", "utf8")), whole("public/assets/kit.bin")), bad: string[] = [], V = new THREE.Vector3(), M = new THREE.Matrix4(), LM = new THREE.Matrix4(); let worst = 0, who = "", deepest = 0, face = "";
    // points all over it, in its own space, with its parts at rest
    const cloud = (f: Fused) => { const o: number[] = [], m = new Motion(); m.rest(f, 0, 0, true); let i = 0; const take = (n: string, at: THREE.Matrix4 | null) => { const p = f.pack.geometry(n).attributes.position, k = Math.max(1, Math.floor(p.count / 700)); for (let q = 0; q < p.count; q += k) { V.fromBufferAttribute(p, q); if (at) V.applyMatrix4(at); o.push(V.x, V.y, V.z); } }; take(f.names[0], null); f.parts.forEach((p, q) => { if (m.place(f, q, i, LM)) take(f.names[q + 1], LM); i += p.m.length; }); return o; };
    const plain = (g: WeaponId) => { const p = kit.geometry(g).attributes.position, o: number[] = []; for (let q = 0; q < p.count; q += 3) o.push(p.getX(q), p.getY(q), p.getZ(q)); return o; };
    /** how far into the head it reaches, 0 to 1 */
    const into = (r: Rig, n: string, pts: number[]) => { const h = bodyOf(n).head, d = r.rows, o = 48; M.copy(r.gun); let most = 0; for (let q = 0; q < pts.length; q += 3) { V.set(pts[q], pts[q + 1], pts[q + 2]).applyMatrix4(M); const x = V.x - d[o + 3], y = V.y - d[o + 7], z = V.z - d[o + 11], X = d[o] * x + d[o + 4] * y + d[o + 8] * z, Y = d[o + 1] * x + d[o + 5] * y + d[o + 9] * z - h.y, Z = d[o + 2] * x + d[o + 6] * y + d[o + 10] * z - h.z, e = 1 - Math.sqrt((X / (h.w * 0.92)) ** 2 + (Y / ((h.top - h.y) * 0.92)) ** 2 + (Z / (h.d * 0.92)) ** 2); if (e > most) most = e; } return most; };
    const go2 = (g: WeaponId, hold: Fused["hold"] | null, pts: number[], n: string, see: (what: string, r: Rig, i: RigIn) => void) => { const r = new Rig(joints(n), n), i = rigIn(); i.gun = g; i.hold = hold; void pts; go(r, i, 0.7); see("stands", r, i); i.aiming = true; i.twist = 0.5; go(r, i, 0.6); see("aims", r, i); i.twist = -1.1; go(r, i, 0.5); see("aims far round", r, i); i.twist = 0; for (let k = 0; k < 3; k++) { i.shots++; let c = 0; go(r, i, 0.3, () => { if (c++ % 3 === 0) see("fires", r, i); }); } i.vz = 4.8; go(r, i, 0.9); { let c = 0; go(r, i, 0.5, () => { if (c++ % 4 === 0) see("runs and aims", r, i); }); } i.aiming = false; go(r, i, 0.6); { let c = 0; go(r, i, 0.5, () => { if (c++ % 4 === 0) see("runs", r, i); }); } i.vz = 0; go(r, i, 0.6); const T = WEAPONS[g].reload, k0 = i.t; let c = 0; go(r, i, T, () => { i.reload = Math.min(0.999, (i.t - k0) / T); if (c++ % 4 === 0) see("reloads", r, i); }); i.reload = -1; i.aiming = true; go(r, i, 0.6); see("after", r, i); };
    const usual = new Map<string, number>(); for (const f of guns) { const pts = cloud(f), own = plain(f.body);
      for (const n of RINGER_IDS) { const key = `${f.body}${n}`; if (!usual.has(key)) { let q = 0; go2(f.body, null, own, n, (_w, r) => { q = Math.max(q, into(r, n, own)); }); usual.set(key, q); } let far = 0, deep = 0, at = "", in_ = "";
        go2(f.body, f.hold, pts, n, (w, r) => { expect(finite(r), `${f.pair} ${n} ${w}`).toBe(true); for (const [m, side] of [[w === "reloads" ? -1 : r.missL, "left"], [r.missR, "right"]] as const) if (m > far) { far = m; at = `${side} hand, ${w}`; } const e = into(r, n, pts); if (e > deep) { deep = e; in_ = w; } });
        if (far > worst) { worst = far; who = `${f.pair} ${n} ${at}`; } if (far > 0.02) bad.push(`${f.pair} ${n}: ${at} is ${(far * 100).toFixed(1)} cm off`); /* a stock may touch the cheek, as the plain gun does */ const over = deep - Math.max(0.3, usual.get(key)! + 0.05); if (deep > deepest) { deepest = deep; face = `${f.pair} ${n} ${in_}, the plain gun ${usual.get(key)!.toFixed(2)}`; } if (over > 0) bad.push(`${f.pair} ${n}: ${in_}, it reaches ${(deep * 100).toFixed(0)} hundredths into the head, the plain gun ${(usual.get(key)! * 100).toFixed(0)}`); } }
    console.log(`${guns.length} fused guns x 10: worst palm ${(worst * 100).toFixed(2)} cm (${who}), deepest in a head ${deepest.toFixed(2)} (${face})`); if (bad.length) console.log(bad.join("\n")); expect(bad).toEqual([]);
  }, 170000);
});

describe("feet on the ground", () => {
  it("a foot that bears weight does not slide, whichever way they go", () => {
    let worst = 0, high = 0; for (const n of RINGER_IDS) { if (n === "juno") continue; for (const [v, a, sneak] of [[4.8, 0, false], [4.8, 2.6, false], [4.8, 1.4, false], [2.4, 0, true], [2.4, -1.2, true], [6, 0, false]] as const) {
      const J = joints(n), r = new Rig(J, n), i = rigIn(); i.gun = "repeater"; i.sneak = sneak; i.vx = Math.sin(a) * v; i.vz = Math.cos(a) * v; go(r, i, 0.8); const was = [NaN, NaN, NaN, NaN]; let down = [NaN, NaN, NaN, NaN];
      go(r, i, 1.6, () => { for (let q = 0; q < 2; q++) { // the ball of the foot as it is really drawn
        const b = q ? 16 : 13, d = r.rows, o = b * 12, j = J[b], x = j[0], y = 0, z = j[2] + j[1] * 1.25, X = i.x - i.vx / 60 + d[o] * x + d[o + 1] * y + d[o + 2] * z + d[o + 3], Y = d[o + 4] * x + d[o + 5] * y + d[o + 6] * z + d[o + 7], Z = i.z - i.vz / 60 + d[o + 8] * x + d[o + 9] * y + d[o + 10] * z + d[o + 11]; if (r.feet[q].down && r.feet[q].pitch >= -0.01) { if (Number.isNaN(down[q * 2])) { down[q * 2] = X; down[q * 2 + 1] = Z; } worst = Math.max(worst, Math.hypot(X - down[q * 2], Z - down[q * 2 + 1])); high = Math.max(high, Math.abs(Y)); } else down[q * 2] = NaN; void was; } });
    } } console.log(`feet: worst slide while standing on it ${(worst * 100).toFixed(2)} cm, worst gap to the ground ${(high * 100).toFixed(2)} cm`); expect(worst).toBeLessThan(0.03); expect(high).toBeLessThan(0.03);
  });
  it("knees point the way the hips do after any number of turns, forward, sideways and backward", () => {
    for (const n of RINGER_IDS) { if (n === "juno") continue; for (const off of [0, 0.5, Math.PI, Math.PI - 0.5]) {
      const J = joints(n), r = new Rig(J, n), i = rigIn(); i.gun = "repeater"; i.aiming = true; const step = () => { i.vx = Math.sin(i.yaw + off) * 4.8; i.vz = Math.cos(i.yaw + off) * 4.8; }; go(r, i, 1.4, () => { i.yaw += 0.15; step(); }); go(r, i, 0.5, step); let worst = 9;
      go(r, i, 0.8, () => { step(); const d = r.rows, at = (b: number) => [0, 2].map((q) => d[b * 12 + q * 4] * J[b][0] + d[b * 12 + q * 4 + 1] * J[b][1] + d[b * 12 + q * 4 + 2] * J[b][2] + d[b * 12 + q * 4 + 3]), y = (b: number) => d[b * 12 + 4] * J[b][0] + d[b * 12 + 5] * J[b][1] + d[b * 12 + 6] * J[b][2] + d[b * 12 + 7]; for (const b of [11, 14]) { const h = at(b), k = at(b + 1), a = at(b + 2), t = (y(b) - y(b + 1)) / Math.max(0.05, y(b) - y(b + 2)); worst = Math.min(worst, k[1] - (h[1] + (a[1] - h[1]) * t)); } }); expect(worst, `${n} ${off}`).toBeGreaterThan(-0.03);
    } }
  });
  it("standing still after a run leaves the feet alone", () => { const r = new Rig(joints("mara"), "mara"), i = rigIn(); i.gun = "nailer"; i.vz = 4.8; go(r, i, 1); i.vz = 0; go(r, i, 1); const a = r.feet.map((f) => [f.x, f.z]); go(r, i, 2); r.feet.forEach((f, q) => { expect(Math.hypot(f.x - a[q][0], f.z - a[q][1])).toBeLessThan(0.005); expect(f.down).toBe(true); }); });
});

describe("the body never holds the shot up", () => {
  it("fires in the same tick with and without a body to pose, and the gun jumps in that very frame", () => {
    const run = (posed: boolean) => { const c = setup(5, "power", []); c.weapons = ["repeater"]; const s = new Sim(c), r = new Rig(joints("mara"), "mara"), i = rigIn(), at: number[] = []; i.gun = "repeater"; i.aiming = true; let n = 0, jump = 0, z = 0; for (let k = 0; k < 90; k++) { s.step({ ...NO_INPUT, b: k > 20 ? B.fire : 0, aim: 10, dist: 40 }); if (s.shotN !== n) { n = s.shotN; at.push(k); } if (posed) { i.dt = 1 / 30; i.t += i.dt; const fresh = i.shots !== s.shotN; i.shots = s.shotN; r.step(i); const Z = r.gun.elements[14]; if (fresh && at.length === 1) jump = z - Z; z = Z; } } return { at, hash: s.hash(), jump }; };
    const a = run(false), b = run(true); expect(a.at.length).toBeGreaterThan(2); expect(a.at[0]).toBe(21); expect(b.at).toEqual(a.at); expect(b.hash).toBe(a.hash); expect(b.jump).toBeGreaterThan(0.01);
  });
});

describe("cost", () => {
  it("one posed body is quick and makes nothing new, and the clips fit the budget", () => {
    const r = new Rig(joints("mara"), "mara"), i = rigIn(); i.gun = "repeater"; i.aiming = true; i.vz = 4.8; go(r, i, 20); const t = performance.now(); go(r, i, 60); const us = ((performance.now() - t) / 3600) * 1000;
    const bin = fs.readFileSync("public/assets/people.bin"), t1 = performance.now(), c = new Crowd(new THREE.Group(), { json, bin: bin.buffer.slice(bin.byteOffset, bin.byteOffset + bin.length) as ArrayBuffer }), ms = performance.now() - t1, im = c.baked.tex.image as { width: number; height: number }; console.log(`a posed body: ${us.toFixed(1)} us a frame; clips ${c.baked.frames} frames, ${((im.width * im.height * 8) / 1048576).toFixed(2)} MB, crowd made in ${ms.toFixed(0)} ms`); expect(us).toBeLessThan(400); expect(im.width * im.height * 8).toBeLessThan(5.5 * 1048576);
  });
});
