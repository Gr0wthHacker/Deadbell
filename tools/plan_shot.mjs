/* One picture for each street plan (public/assets/pic/plan_ID.webp), and the job pictures that came with them. Light, sky and saving are those of tools/pics.mjs.
   All:    xvfb-run -a -s "-ac -screen 0 1280x1024x24" node tools/plan_shot.mjs
   Some:   ... node tools/plan_shot.mjs ferry canal job_cart
   Scout:  ... node tools/plan_shot.mjs --scout /tmp/dir ferry canal    (eight cameras for each, times two seeds) */
import fs from "node:fs"; import path from "node:path"; import { pathToFileURL } from "node:url";
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), ".."), av = process.argv.slice(2), scout = av[0] === "--scout" ? av[1] : "", names = av.slice(scout ? 2 : 0);

// ------------------------------------------------------------------ where to look
/* at: what the camera turns round: a prop, a building kind, a floor (s9 is water), "mid" or [x, y]. The one nearest the middle counts, or the biggest building.
   d: how far, el: how high it looks down, az: from which side (0 is the south), open: roofs to take off, seed, time: 0 dusk, 1 evening, 2 day. up: meters above the ground it aims at */
const V = {
  square: { at: "p:fountain", d: 23, el: 0.42, az: 5.7 }, canal: { at: "s9", d: 27, el: 0.5, az: 5.7 }, market: { at: "b:shed", d: 30, el: 0.6, az: 5.7, open: "shed" }, cathedral: { at: "b:shed", d: 38, el: 0.46, az: 5.1 }, ramparts: { at: "b:tower", d: 38, el: 0.5, az: 5.7 },
  yards: { at: "b:home", d: 25, el: 0.48, az: 5.7, seed: 3 }, crescent: { at: "mid", d: 44, el: 0.6, az: 5.7 }, allotments: { at: "mid", d: 28, el: 0.58, az: 0.2, seed: 3 }, school: { at: "mid", d: 42, el: 0.58, az: 5, seed: 3 }, towers: { at: "b:tower", d: 38, el: 0.36, az: 5.9 },
  stacks: { at: "mid", d: 30, el: 0.5, az: 5.7 }, fishmarket: { at: "s9", d: 31, el: 0.6, az: 0.75, dx: -9, dy: -2, seed: 3 }, tankfarm: { at: "p:tank", d: 32, el: 0.42, az: 5.7, seed: 3 }, drydock: { at: "b:ship", d: 37, el: 0.48, az: 5.7, seed: 3 }, ferry: { at: "b:bridge", d: 40, el: 0.48, az: 1, time: 1, exp: 1.9 },
  yard: { at: "p:wagon", d: 25, el: 0.36, az: 4.95, time: 2 }, station: { at: "mid", d: 40, el: 0.52, az: 4.95, open: "work", time: 2 }, roundhouse: { at: "mid", d: 36, el: 0.6, az: 5.7, seed: 3 }, sheds: { at: "b:work", d: 36, el: 0.52, az: 5.7, open: "work", time: 0 }, viaduct: { at: "arch", d: 21, el: 0.17, az: 0.2, seed: 3, up: 2.6, fov: 58 },
  clearings: { at: "p:campfire", d: 19, el: 0.42, az: 4.95, time: 2 }, lake: { at: "s9", d: 40, el: 0.48, az: 5.7, time: 1, exp: 1.7 }, sawmill: { at: "s9", d: 36, el: 0.46, az: 0.2, seed: 3 }, fairground: { at: "mid", d: 33, el: 0.44, az: 5.7, seed: 3, time: 1, exp: 1.7 }, quarry: { at: "s9", d: 46, el: 0.5, az: 5.7 },
  atrium: { at: "p:fountain|kiosk", d: 25, el: 0.56, az: 5.7, seed: 3, time: 1, exp: 1.7 }, cinema: { at: "b:hall", d: 33, el: 0.66, az: 5.7, seed: 3, time: 1, exp: 1.7 }, garage: { at: "p:car_", d: 27, el: 0.5, az: 0.9, dx: -5, dy: -2, seed: 3, time: 1, exp: 1.8 }, museum: { at: "mid", d: 27, el: 0.58, az: 5.7, time: 1, exp: 1.6 }, hotel: { at: "mid", d: 36, el: 0.62, az: 5.7, seed: 3, time: 1, exp: 1.6 },
};
// ------------------------------------------------------------------ the goals. Parts as in tools/pics.mjs
const JOBS = {
  job_hold: { parts: [["sandbags", -0.62, 0, 0.55, 0.12, 1.1], ["sandbags", 0.72, 0, 0.5, -0.12, 1.1], ["@odell", 0, 0, -0.35, 0.12, "idle", 0.5, "scattergun", { ready: 1, twist: 0.5 }]], az: -0.1, el: 0.12, float: 1, crop: [0.1, 2.2, 0.02], exp: 1.2 },
  job_lamps: { parts: [["u_lantern", 0, 0, 0.25, 0.3, 1.25], ["u_lantern", -0.62, 0, -0.55, 0.1, 0.85], ["u_lantern", 0.66, 0, -0.65, 0.5, 0.85]], az: -0.12, el: 0.12, bloom: 0.8 },
  job_cart: { parts: [["handcart", 0, 0, 0, 0, 1.2], ["crate", -0.1, 0.62, 0.1, 0.2, 0.62], ["bell_hand", 0.1, 1.12, 0.1, 0.4, 1.7]], az: -0.55, el: 0.22 },
  job_pit: { parts: [["x_hatch", 0, 0, 0.2, 0], ["@drifter_a", -0.1, 0, -1.15, 0.12, "walk", 0.4, null, { tint: 0xa9b4ba }], ["@drifter_b", 0.85, 0, -1.35, -0.4, "walk", 0.9, null, { tint: 0xb8a48e }]], az: -0.12, el: 0.42 },
  job_quiet: { parts: [["bell_musicbox", -0.42, 0, 0.4, -0.3, 3.1], ["@drifter_a", 0.5, 0, -0.4, 2.7, "idle", 0.5, null, { tint: 0xa9b4ba }]], az: -0.15, el: 0.16 },
};

const PLANS = Object.keys(V), todo = names.length ? names : [...PLANS, ...Object.keys(JOBS)];
/** a trapdoor standing open: striped frame, black inside, two leaves thrown back */
function hatch(M, THREE) {
  const m = new M.Merge(), I = new THREE.Matrix4(), box = (w, h, d, x, y, z, c, r = 0) => m.add(M.paint(new THREE.BoxGeometry(w, h, d).rotateZ(r).translate(x, y, z), c, 0.8), I);
  box(1.7, 0.02, 1.5, 0, 0.02, 0, 0x050505); for (const s of [-1, 1]) for (let i = 0; i < 8; i++) { box(0.25, 0.14, 0.18, -0.87 + i * 0.25, 0.07, s * 0.82, (i + (s > 0 ? 1 : 0)) % 2 ? 0xe8b030 : 0x24221f); if (i < 7) box(0.18, 0.14, 0.24, s * 0.92, 0.07, -0.72 + i * 0.24, i % 2 ? 0xe8b030 : 0x24221f); }
  for (const s of [-1, 1]) { for (let i = 0; i < 4; i++) box(0.8, 0.07, 0.36, s * 1.33, 0.36, -0.57 + i * 0.38, i % 2 ? 0x8a5c34 : 0x9c6a3e, s * 0.75); for (const z of [-0.5, 0.5]) box(0.8, 0.05, 0.1, s * 1.3, 0.42, z, 0x4a4e50, s * 0.75); }
  return m.build();
}
globalThis.PS = { hatch, ROOT, V, JOBS, scout, todo };
// the drawing half of tools/pics.mjs, then this file's own end
let src = fs.readFileSync(path.join(ROOT, "tools/pics.mjs"), "utf8").replace(/path\.resolve\(path\.dirname\(new URL\(import\.meta\.url\)\.pathname\), "\.\."\)/, "globalThis.PS.ROOT").replace(/want = scout \?[^;]*;/, `want = globalThis.PS.todo.some((n) => !n.startsWith("job_")) ? ["place_x"] : ["job_x"];`).replace("biome: id, job:", "biome: id, layout: p.layout, mood: p.mood ?? \"plain\", job:").replace("line: 4, mix", "line: p.line ?? 12, mix").replace("left: -26, right: 26, top: 26, bottom: -26", "left: -42, right: 42, top: 42, bottom: -42").replace("addScaledVector(d, 15)", "addScaledVector(d, p.reach ?? 15)").replace("dd < 45", "dd < (p.lampFar ?? 45)");
src = src.replace("geo = (n) => (", "geo = (n) => (n === \"x_hatch\" ? (skins.get(n) ?? (skins.set(n, globalThis.PS.hatch(M, THREE)), skins.get(n))) : ");
src = src.slice(0, src.indexOf("\nif (scout) {"));
src += `
const { V, JOBS, todo } = globalThis.PS, PSc = globalThis.PS.scout, BY = Object.fromEntries(LAYOUTS_.map((l) => [l.id, l])); Object.assign(P, JOBS);
function focus(z, at) {
  if (Array.isArray(at)) return at; const mx = z.w / 2, my = z.h / 2, near = (L) => L.sort((a, b) => Math.hypot(a[0] - mx, a[1] - my) - Math.hypot(b[0] - mx, b[1] - my))[0];
  if (at === "arch") { const L = z.buildings.filter((b) => b.kind === "pier"), k = L.map((a) => [a, L.find((b) => b.y === a.y && b.x > a.x)]).filter((q) => q[1]).map(([a, b]) => [(a.x + b.x + b.w) / 2, a.y + 1.5]); return near(k); }
  if (at.startsWith("p:")) { const L = z.props.filter((p) => new RegExp(at.slice(2)).test(p.k)).map((p) => [p.x, p.y]); if (L.length) return near(L); }
  if (at.startsWith("b:")) { const L = z.buildings.filter((b) => b.kind === at.slice(2)).sort((a, b) => b.w * b.h - a.w * a.h); if (L.length) return [L[0].x + L[0].w / 2, L[0].y + L[0].h / 2]; }
  if (at.startsWith("s")) { const k = +at.slice(1), L = []; z.surf.forEach((v, i) => { if (v === k) L.push([(i % z.w) + 0.5, Math.floor(i / z.w) + 0.5]); }); if (L.length) { const cx = L.reduce((a, q) => a + q[0], 0) / L.length, cy = L.reduce((a, q) => a + q[1], 0) / L.length; return L.sort((a, b) => Math.hypot(a[0] - cx, a[1] - cy) - Math.hypot(b[0] - cx, b[1] - cy))[0]; } }
  return [mx, my];
}
function scene(id, p) {
  const biome = BY[id].biome, S = placeScene(biome, { ...p, seed: p.seed ?? 8, time: p.time ?? 0, layout: id, near: p.near ?? p.d * 0.9 + 10, far: p.far ?? p.d * 2 + 75, reach: p.d, lampFar: 60 });
  const cars = S.z.hazards.filter((h) => h.k === "car"), of = (k, n, y = 0) => S.z.hazards.filter((h) => h.k === k).map((h) => [n, h.x, y, h.y, -h.r || h.x]);
  for (const [i, n] of ["car_a", "car_b", "car_c"].entries()) { const L = cars.filter((h) => h.v % 3 === i).map((h, j) => [n, h.x, 0, h.y, -h.r, 1, 0, 0, [0x4a86a0, 0xc05038, 0xd0a048][(j + i) % 3]]); if (L.length) S.s.add(inst(n, L)); }
  for (const [k, n] of [["drum", "drum"], ["hydrant", "hydrant"], ["cable", "cable_pole"]]) { const L = of(k, n); if (L.length) S.s.add(inst(n, L)); }
  return S;
}
function cut(S, open) { S.s.traverse((o) => { if (o.userData.roof === undefined) return; o.visible = !open || !new RegExp(open).test(o.userData.roof); }); }
function camOf(S, p, w, h) { const [cx, cy] = focus(S.z, p.at), az = p.az ?? 0, el = p.el, d = p.d, up = p.up ?? 1; return S.view([cx + (p.dx ?? 0) + Math.sin(az) * Math.cos(el) * d, up + Math.sin(el) * d, cy + (p.dy ?? 0) + Math.cos(az) * Math.cos(el) * d], [cx + (p.dx ?? 0), up, cy + (p.dy ?? 0)], p.fov ?? 46, w, h); }
if (PSc) { fs.mkdirSync(PSc, { recursive: true });
  for (const id of todo) { const t = Date.now(), w = 384, h = 216, cv = createCanvas(w * 4, h * 4), g = cv.getContext("2d"); g.font = "bold 14px sans-serif"; let i = 0; for (const seed of (process.env.SEEDS ?? "8,3").split(",").map(Number)) { const p = { ...V[id], seed }, S = scene(id, p); cut(S, p.open); for (let k = 0; k < 8; k++, i++) { const q = { ...p, az: (k / 8) * PI * 2 + 0.2 }, a = finishPlace(BY[id].biome, S, camOf(S, q, w, h), w, h, 1, 3), d = new Uint8ClampedArray(w * h * 4); for (let j = 0; j < d.length; j++) d[j] = a[j] * 255; const X = (i % 4) * w, Y = Math.floor(i / 4) * h; g.putImageData(new ImageData(d, w, h), X, Y); g.fillStyle = "#fff"; g.fillText(\`\${seed} az \${q.az.toFixed(2)}\`, X + 5, Y + 16); } }
    fs.writeFileSync(path.join(PSc, id + ".jpg"), cv.toBuffer("image/jpeg", 82)); console.log(id, Date.now() - t, "ms"); } process.exit(0); }
let sum = 0; for (const n of todo) { let b = 0; if (JOBS[n]) b = item(n); else { const p = V[n], [w, h] = sizeOf("place_x"), S = scene(n, p); cut(S, p.open); let a = finishPlace(BY[n].biome, S, camOf(S, p, w, h), w, h, SS, p.seed ?? 8); for (let q = p.q ?? 80; ; q -= 5) { b = save("plan_" + n, a, w, h, q); if (b < 46500 || q < 25) break; } } sum += b; console.log(n, (b / 1024).toFixed(0) + " KB", gl.getError() || ""); }
console.log(todo.length, "pictures,", (sum / 1024).toFixed(0), "KB"); process.exit(0);
`;
src = src.replace(`export { PIC_NAMES } from "./src/ui/pics.ts";`, `export { PIC_NAMES } from "./src/ui/pics.ts"; export { LAYOUTS } from "./src/core/levels.ts";`).replaceAll("LAYOUTS_", "M.LAYOUTS").replace("s.add(wld.group);", "s.add(wld.group); for (const [i, m] of wld.roofs) m.userData.roof = z.buildings[i - 1].kind;");
const js = path.join(ROOT, "node_modules/.cache", `plan_shot_${process.pid}.mjs`); fs.writeFileSync(js, src); process.on("exit", () => fs.rmSync(js, { force: true })); await import(pathToFileURL(js));
