/** Terminus Nine: the living picture behind the title screen. Buildings appear as you build them. */
import * as THREE from "three";
import type { Save } from "../core/meta";
import { Crowd, type PeoplePack } from "./crowd";
import { Fx, Glows } from "./fx";
import { kitMaterial, kitUniforms, type Pack } from "./pack";
import { Merge, paint } from "./world";

const PLACE: [string, string, number, number, number, number][] = [ // id, model, x, z, turn, scale
  ["workshop", "depot_workshop", -7.4, -15.5, 0.12, 1], ["foundry", "depot_foundry", 7.6, -16, -0.12, 1], ["bunkhouse", "depot_bunkhouse", -15, -19.5, 0.3, 1], ["infirmary", "depot_infirmary", 15.5, -19, -0.3, 1], ["greenhouse", "depot_greenhouse", 4.4, -25, -0.05, 1], ["mast", "depot_mast", -3.4, -24, 0.1, 1],
];
export class DepotScene {
  scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(34, 1, 0.5, 160); private crowd: Crowd; private fx: Fx; private glow: Glows; private mesh: THREE.Mesh | null = null; private mat = kitMaterial({ key: "depot", fade: false }); private t = 0; private key = ""; private guests = 0; private who = "mara"; private lights: [number, number, number, number, number][] = [];
  constructor(private r: THREE.WebGLRenderer, private kit: Pack, people: PeoplePack, low = false) {
    this.scene.background = new THREE.Color(0x16242c); this.scene.fog = new THREE.Fog(0x22363f, 20, 62); this.scene.add(new THREE.HemisphereLight(0x86a8bc, 0x3c342c, 1.15)); const m = new THREE.DirectionalLight(0xa9c6e6, 1.7); m.position.set(-9, 14, 8); m.castShadow = true; m.shadow.mapSize.set(1024, 1024); Object.assign(m.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 1, far: 50 }); m.shadow.normalBias = 0.05; this.scene.add(m);
    const l = (c: number, i: number, x: number, y: number, z: number, d: number) => { const p = new THREE.PointLight(c, i, d, 1.6); p.position.set(x, y, z); this.scene.add(p); }; l(0xffb45e, 34, -2.4, 1, 1.4, 12); l(0xffc88a, 34, 3.1, 3.2, -2.1, 13); l(0xffb066, 80, -7, 3.4, -11, 18); l(0xff8a48, 80, 6.6, 3.4, -12, 18); l(0xffd8a8, 9, 1.6, 2.4, 5, 7);
    const g = new THREE.Mesh(paint(new THREE.PlaneGeometry(120, 120, 60, 60).rotateX(-Math.PI / 2), 0x55524a, 0.95, 0, 0.09), this.mat); g.receiveShadow = true; this.scene.add(g); this.crowd = new Crowd(this.scene, people, 14, { low }); this.fx = new Fx(this.scene, 0.4); this.glow = new Glows(this.scene, 40);
  }
  set(s: Save, guild: boolean) {
    const key = JSON.stringify([s.depot, guild, Math.min(6, s.rescued)]); this.who = s.ringer; this.guests = Math.min(5, Math.ceil(s.rescued / 2)); if (key === this.key) return; this.key = key; if (this.mesh) { this.scene.remove(this.mesh); this.mesh.geometry.dispose(); }
    const m = new Merge(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), M = new THREE.Matrix4(), put = (n: string, x: number, z: number, r = 0, sc = 1, y = 0, tint: number | null = null) => { if (this.kit.has(n)) m.add(this.kit.geometry(n), M.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(up, r), new THREE.Vector3(sc, sc, sc)), tint); };
    this.lights = []; for (const [id, model, x, z, r, sc] of PLACE) if (s.depot[id as keyof Save["depot"]] > 0) put(model, x, z, r, sc); else { for (let i = 0; i < 4; i++) put(["pallet_goods", "sandbags", "rubble", "crate"][i], x * 0.86 + Math.sin(i * 2.1 + x) * 2, z * 0.86 + Math.cos(i * 1.7 + z) * 1.6, i + x, 1); put("woodpile", x * 0.8, z * 0.8 + 1.4, 0.4); }
    if (guild) put("guildhall", 0.6, -33, 0, 1.4); for (let i = 0; i < 26; i++) { const a = -Math.PI * (0.02 + (i / 25) * 0.96), R = 27 + ((i * 7) % 5); put(["pine_a", "pine_b", "pine_c", "tree_oak"][i % 4], Math.cos(a) * R, Math.sin(a) * R * 0.95 - 13, i, 1.3 + ((i * 3) % 4) * 0.18); }
    for (let x = -28; x <= 28; x += 4) put("rail", x, -8.4, 0); put("sleepers", -5.6, -1.8, 0.2); put("tram", 3.4, -8.4, 0, 1); put("tram_post", -2.7, -5.6, 0.2, 1); put("lamp_street", 3.6, -2.2, Math.PI, 1); put("campfire", -2.4, 1.4, 0, 1.1); put("bench", -4.1, 0.4, 1, 1); put("sofa", -1.4, -0.5, 0.25, 1); put("crate", 2.4, -1.6, 0.3, 1); put("barrel", 3.3, -1.2, 0, 1); put("sign_post", -4.2, -5.4, 0.3, 1); put("handcart", 4.3, 0.2, 0.7, 1); put("plant_pot", 0.4, -3, 0, 1); put("banner", -4.6, -11.4, 0, 1, 0, 0xc05a2c); for (const [x, z] of [[-7, -11], [5.8, -11.4], [-1, -17], [2.4, -21]]) { put("lamp_street", x, z, x > 0 ? Math.PI : 0); this.lights.push([x + (x > 0 ? -0.4 : 0.4), 3.4, z, 1.3, 0xffc478]); }
    const g = m.build(); if (g) { this.mesh = new THREE.Mesh(g, this.mat); this.mesh.castShadow = this.mesh.receiveShadow = true; this.scene.add(this.mesh); }
  }
  /** how much of the picture the panels cover at the bottom, 0 to 1 */
  render(dt: number, w: number, h: number, still = false) {
    this.t += dt; const T = this.t, a = w / h; if (Math.abs(this.cam.aspect - a) > 1e-4) { this.cam.aspect = a; } kitUniforms.uFade.value = 0; kitUniforms.uGlow.value = 1.5; const sw = still ? 0 : Math.sin(T * 0.17) * 0.8, wide = a > 1; this.cam.fov = wide ? 30 : 40; this.cam.position.set(sw + (wide ? -1 : 0.3), wide ? 3.6 : 4.3, wide ? 13.5 : 13.6); this.cam.lookAt(0.2 + sw * 0.3, wide ? 1.7 : 1.7, -2); this.cam.setViewOffset(w, h, wide ? -w * 0.16 : 0, wide ? h * 0.04 : h * 0.155, w, h); this.cam.updateProjectionMatrix();
    const c = this.crowd; c.begin(T); c.focusX = 0; c.focusZ = 0; c.add(this.who, 0.85, 0, 2.9, 0.1, "idle", T, { scale: 1.12 }); const spots: [string, number, number, number, string][] = [["survivor_a", -3.7, 0.6, 1.1, "sit"], ["survivor_b", -1.5, -0.35, 0.1, "sit"], ["dog", 1.9, 1.5, -0.5, "sit"], ["survivor_b", -6, -3.4, 0.7, "work"], ["survivor_a", 6.5, -3.4, -0.7, "work"]]; spots.slice(0, this.guests).forEach(([m, x, z, r, k], i) => c.add(m, x, k === "sit" && m !== "dog" ? 0.12 : 0, z, r, c.has(m) ? (k as never) : "idle", T + i * 0.7, {})); c.end();
    const g = this.glow; g.begin(); g.add(-2.4, 0.5, 1.4, 1.5 + Math.sin(T * 9) * 0.08, 0xff8a3a, 0.7); g.add(-2.4, 0.05, 1.4, 4.6, 0xff8a3a, 0.45, true); g.add(3.2, 3.42, -2.2, 1.2, 0xffd08a, 0.9); g.add(3.2, 0.06, -2.2, 5, 0xffc478, 0.3, true); for (const [x, y, z, r, k] of this.lights) { g.add(x, y, z, r, k, 0.8); g.add(x, 0.06, z, 4.5, k, 0.25, true); } g.add(9.6, 1.2, -8.4, 2, 0xfff0c0, 0.7); g.end();
    if (Math.random() < 0.6) this.fx.p(-2.4 + (Math.random() - 0.5) * 0.5, 0.3, 1.4 + (Math.random() - 0.5) * 0.5, 0, 1.3, 0, -0.9, Math.random() < 0.6 ? 0xff7a1e : 0xffc04a, 0.8, 0.2, 0.04, 0.8, 1, 0.3); if (Math.random() < 0.05) this.fx.p(-2.4, 0.7, 1.4, (Math.random() - 0.5) * 0.7, 1.4, 0, -0.2, 0xffb060, 1, 0.03, 0.02, 2.4, 1, 0.1); this.fx.tick(T); this.r.toneMappingExposure = 1.2; this.r.render(this.scene, this.cam);
  }
}
