// Contact sheets of the cast, drawn by the game's own code.
// Usage: xvfb-run -a -s "-ac -screen 0 1280x1024x24" node tools/people_shot.mjs OUT.png MODE [names|clips...]
//   MODE close: big, front and back. row: side by side. game: camera height used in play. clip NAME clip...: frames through clips. crowd: a mixed crowd
//   BIG=2 makes the cells of bust and hands larger. hands: the right hand on a bar (or CLIP=idle for those who hold nothing) where a grip goes, from outside and inside. bust: head only, filling the frame, front and three quarter, whatever the size of the body
//   bench [150]: draw calls, triangles and milliseconds a frame for a crowd of that many, no picture. LOWQ=1 uses the material for slow phones, NEAR=8 the full models within 8 m
//   STAGE=2 shows a late boss broken that far, FADE=0.8 the hush unseen
//   PAD=1 puts the padded clothes on in close and face mode. TURN=0.6 turns the head in face mode, radians. NIGHT=1 lights the sheet like the darkest street. LO=1 forces the light meshes
import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module"; import { pathToFileURL } from "node:url";
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const T = createRequire("/home/user/tools/gl/package.json");
const createGL = T("gl"), { PNG } = T("pngjs");
const R = createRequire(path.join(ROOT, "package.json"));
const esbuild = R("esbuild");
const tmp = path.join(ROOT, "node_modules/.cache"); fs.mkdirSync(tmp, { recursive: true });
const outJs = path.join(tmp, `crowd_shot_${process.pid}.mjs`);
await esbuild.build({ entryPoints: [path.join(ROOT, "src/render/crowd.ts")], bundle: true, format: "esm", external: ["three"], outfile: outJs, logLevel: "error" });
const THREE = await import("three"); const { Crowd } = await import(pathToFileURL(outJs)); fs.unlinkSync(outJs);
const base = process.env.PEOPLE ?? path.join(ROOT, "public/assets/people"); // PEOPLE=/tmp/x/people looks at characters built with PEOPLE_OUT
const json = JSON.parse(fs.readFileSync(base + ".json")); const b = fs.readFileSync(base + ".bin");
const pack = { json, bin: b.buffer.slice(b.byteOffset, b.byteOffset + b.length) };
const [out, mode, ...rest] = process.argv.slice(2);
const all = Object.keys(json.meshes).filter((k) => !k.endsWith("_lo"));

// a stand-in rifle to check the grip
const rifle = new THREE.Group(); { const m = new THREE.MeshStandardMaterial({ color: 0x8a6a48, roughness: 0.5, metalness: 0.4 }); const a = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.08, 0.5), m); a.position.z = 0.15; const b = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.4, 8), m); b.rotation.x = Math.PI / 2; b.position.set(0, 0.02, 0.55); rifle.add(a, b); rifle.traverse((o) => (o.castShadow = true)); rifle.matrixAutoUpdate = false; }
if (mode === "hands") { rifle.clear(); const m = new THREE.MeshStandardMaterial({ color: 0x8f9aa0, roughness: 0.45, metalness: 0.5 }), w = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.19, 12), new THREE.MeshStandardMaterial({ color: 0x8a5a34, roughness: 0.6 })), b = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.05, 0.3), m); w.position.set(0.028, -0.01, 0); b.position.set(0.028, 0.1, 0.07); rifle.add(w, b); }
const PAD = { ...(process.env.PAD ? { pad: { coat: true, boots: true } } : {}), ...(process.env.STAGE ? { stage: +process.env.STAGE } : {}), ...(process.env.FADE ? { fade: +process.env.FADE } : {}) };
const gun = (c, n, clip, t, tw) => { rifle.visible = clip === "aim"; if (rifle.visible) { c.handMatrix(n, clip, t, 10, rifle.matrix, tw); rifle.matrixWorldNeedsUpdate = true; } };
let W = 1500, H = 1000;
let cells = []; // {draw(crowd), cam, x,y,w,h}
const persp = (d, h, look, fov = 26, yaw = 0) => (asp) => { const c = new THREE.PerspectiveCamera(fov, asp, 0.1, 100); c.position.set(Math.sin(yaw) * d, h, Math.cos(yaw) * d); c.lookAt(0, look, 0); return c; };
if (mode === "close") {
  const n = rest.length ? rest : all, cols = Math.min(4, n.length), rows = Math.ceil(n.length / cols), cw = Math.floor(1560 / cols), ch = Math.floor(cw * 0.82);
  W = cw * cols; H = ch * rows;
  n.forEach((k, i) => { const m = json.meshes[k], h = Math.max(m.max[1], (m.max[0] - m.min[0]) * 0.8), sp = Math.max(0.55, (m.max[0] - m.min[0]) * 0.55); cells.push({ x: (i % cols) * cw, y: Math.floor(i / cols) * ch, w: cw, h: ch, cam: persp(h * 2.75, h * 0.95, h * 0.47), draw: (c) => { c.add(k, -sp, 0, 0, 0.45, "idle", 0.4, { tint: 0x9aa7b0, ...(process.env.HOT ? { hot: +process.env.HOT } : {}), ...PAD }); c.add(k, sp, 0, 0, Math.PI + 0.45, "idle", 0.4, { tint: 0xb09a86, ...PAD }); } }); });
} else if (mode === "rest" || mode === "face") {
  const n = rest, cols = Math.min(4, n.length), rows = Math.ceil(n.length / cols), cw = Math.floor(1560 / cols), ch = cw; W = cw * cols; H = ch * rows;
  n.forEach((k, i) => { const m = json.meshes[k], y = m.joints[4][1] + 0.06; cells.push({ x: (i % cols) * cw, y: Math.floor(i / cols) * ch, w: cw, h: ch, cam: persp(1.5, y + 0.25, y - 0.03, 26, 0), draw: (c) => c.add(k, 0, 0, 0, +(process.env.TURN ?? 0.35), "idle", 0, PAD) }); });
} else if (mode === "bust") {
  const n = rest, cols = Math.min(6, n.length * 2), rows = Math.ceil((n.length * 2) / cols), cw = Math.round(260 * +(process.env.BIG ?? 1)), ch = Math.round(290 * +(process.env.BIG ?? 1)); W = cw * cols; H = ch * rows;
  n.forEach((k, i) => { const m = json.meshes[k], nk = m.joints[3], hd = m.joints[4], y = hd[1] + (hd[1] - nk[1]) * 0.9, z = hd[2], d = Math.max(0.95, (hd[1] - nk[1]) * 9) * +(process.env.FAR ?? 1); [0.12, 0.75].forEach((t, j) => { const q = i * 2 + j; cells.push({ x: (q % cols) * cw, y: Math.floor(q / cols) * ch, w: cw, h: ch, cam: (asp) => { const c = new THREE.PerspectiveCamera(24, asp, 0.05, 100); c.position.set(0, y + d * 0.08, z + d); c.lookAt(0, y, z); return c; }, draw: (c) => c.add(k, 0, 0, 0, t, "idle", 0, PAD) }); }); });
} else if (mode === "head") { // tight on the face: front, three quarter, side
  const n = rest, cols = Math.min(6, n.length * 3), rows = Math.ceil((n.length * 3) / cols), cw = Math.round(330 * +(process.env.BIG ?? 1)), ch = Math.round(400 * +(process.env.BIG ?? 1)); W = cw * cols; H = ch * rows;
  n.forEach((k, i) => { const m = json.meshes[k], hd = m.joints[4], y = hd[1] + 0.135, z = hd[2] + 0.02, d = 1.25; [0.0, 0.55, 1.45].forEach((t, j) => { const q = i * 3 + j; cells.push({ x: (q % cols) * cw, y: Math.floor(q / cols) * ch, w: cw, h: ch, cam: (asp) => { const c = new THREE.PerspectiveCamera(17, asp, 0.05, 100); c.position.set(0, y + 0.06, z + d); c.lookAt(0, y, z); return c; }, draw: (c) => c.add(k, -Math.sin(t) * (hd[2] + 0.01), 0, z - Math.cos(t) * (hd[2] + 0.01), t, "idle", 0, PAD) }); }); });
} else if (mode === "hands") {
  const n = rest, cols = Math.min(6, n.length * 3), rows = Math.ceil((n.length * 3) / cols), cw = Math.round(260 * +(process.env.BIG ?? 1)), ch = cw; W = cw * cols; H = ch * rows;
  n.forEach((k, i) => { [[-1, 0.35, 0.25], [0.6, 0.3, 0.9], [0.15, 0.95, 0.35]].forEach((v, j) => { const q = i * 3 + j; cells.push({ x: (q % cols) * cw, y: Math.floor(q / cols) * ch, w: cw, h: ch, cam: (asp) => { const h = new THREE.Vector3().setFromMatrixPosition(crowd.handMatrix(k, process.env.CLIP ?? "aim", 0.3, 10, new THREE.Matrix4(), 0)), c = new THREE.PerspectiveCamera(22, asp, 0.05, 100); c.position.copy(h).add(new THREE.Vector3(...v).normalize().multiplyScalar(0.85)); c.lookAt(h); return c; }, draw: (c) => { c.add(k, 0, 0, 0, 0, process.env.CLIP ?? "aim", 0.3); gun(c, k, process.env.CLIP ?? "aim", 0.3, 0); } }); }); });
} else if (mode === "row") {
  const n = rest.length ? rest : ["mara", "wren", "odell", "ash", "juno", "bram", "tilda", "hollis", "vesper", "cass", "button"], w = 1.02; W = 1900; H = 500;
  cells.push({ x: 0, y: 0, w: W, h: H, cam: persp(16, 2.4, 1.08, 10.4), draw: (c) => n.forEach((k, i) => c.add(k, (i - (n.length - 1) / 2) * w * 0.95 * (k === "button" ? 0.96 : 1), 0, 0, 0.3, "idle", 0.4 + i * 0.5, PAD)) });
} else if (mode === "clip") {
  const [name, ...cl] = rest, F = 8, rows = cl.length, cw = 190, ch = 210; W = cw * F; H = ch * rows;
  const h = Math.max(1.1, json.meshes[name].max[1]);
  cl.forEach((q, r) => { for (let f = 0; f < F; f++) cells.push({ x: f * cw, y: r * ch, w: cw, h: ch, cam: persp(h * 3.3, h * 1.1, h * 0.45, 26, 1.0), draw: (c) => { const [a, u] = q.split("+"); const d = c.dur(name, a); c.add(name, 0, 0, 0, 0, a, d * f / (F - 0.99), u ? { upper: u, timeU: 0.3, twist: 0.4 } : PAD); gun(c, name, u ?? a, u ? 0.3 : d * f / (F - 0.99), u ? 0.4 : 0); } }); });
} else if (mode === "game" || mode === "crowd") {
  const cam = (asp) => { const c = new THREE.PerspectiveCamera(32, asp, 0.1, 100), a = 55 * Math.PI / 180; c.position.set(0, Math.sin(a) * 15, Math.cos(a) * 15); c.lookAt(0, 0.6, 0); return c; };
  W = mode === "game" ? 1500 : 1000; H = mode === "game" ? 900 : 1100;
  cells.push({ x: 0, y: 0, w: W, h: H, cam, draw: (c) => {
    if (mode === "game") { const n = rest.length ? rest : all, cols = 8; n.forEach((k, i) => { const r = Math.floor(i / cols); c.add(k, (i % cols - 3.5) * 1.85, 0, (r - 1) * 2.5, 0.5, json.meshes[k].joints && k === "low" ? "crawl" : ["mara", "wren", "odell", "ash", "juno", "bram", "tilda", "hollis", "vesper", "cass", "button"].includes(k) ? "run" : "walk", 0.2 + i * 0.13, { tint: [0x8fa0a8, 0xa89a86, 0x7f8f7a, 0x9a8088][i % 4] }); }); }
    else { let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647; const pool = rest.length ? rest : ["drifter_a", "drifter_b", "drifter_c", "drifter_a", "drifter_b", "drifter_c", "skitter", "blister", "listener", "slab", "gob", "crier"].filter((k) => k in json.meshes);
      for (let i = 0; i < 70; i++) { const a = rnd() * 6.28, r = 1.7 + rnd() * 4.4, x = Math.cos(a) * r, z = Math.sin(a) * r; const k = pool[Math.floor(rnd() * pool.length)]; c.add(k, x, 0, z, Math.atan2(-x, -z), i % 9 === 0 ? "fall" : i % 5 === 0 ? "strike" : "walk", rnd() * 2, { tint: [0x8fa0a8, 0xa89a86, 0x7f8f7a, 0x9a8088, 0x76818c][i % 5], burn: i % 13 === 0 ? 1 : 0, flash: i % 17 === 0 ? 1 : 0, scale: 0.94 + rnd() * 0.14 }); }
      c.add("mara", 0, 0, 0, 0.6, "run", 0.2, { upper: "aim", timeU: 0, twist: 0.4 }); }
  } });
}
if (mode === "bench") { W = 720; H = 1280; }
const SS = mode === "bench" ? 1 : 2; // draw large, then shrink
const gl = createGL(W * SS, H * SS, { preserveDrawingBuffer: true, antialias: true, createWebGL2Context: true });
const canvas = { width: W * SS, height: H * SS, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => gl };
const r = new THREE.WebGLRenderer({ canvas, context: gl }); r.setSize(W * SS, H * SS, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.25; r.autoClear = false;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x26343a);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ color: 0x4a5350, roughness: 0.95 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
scene.add(new THREE.HemisphereLight(0x9fc4d0, 0x3a3a34, 1.5));
const sun = new THREE.DirectionalLight(0xffd0a0, 2.6); sun.position.set(-5, 8, 6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, (["head", "face", "bust", "close"].includes(mode) ? { left: -1.8, right: 1.8, top: 1.9, bottom: -1.9 } : { left: -9, right: 9, top: 9, bottom: -9 })); sun.shadow.normalBias = ["head", "face", "bust", "close"].includes(mode) ? 0.012 : 0.03; if (["head", "face", "bust", "close"].includes(mode)) { sun.target.position.set(0, 1, 0); sun.position.y += 1; scene.add(sun.target); } scene.add(sun);
const rim = new THREE.DirectionalLight(0x7fb8d0, 1.4); rim.position.set(6, 5, -7); scene.add(rim);
if (process.env.NIGHT) { scene.children.find((o) => o.isHemisphereLight).intensity = 0.7; sun.color.setHex(0x9ab4d2); sun.intensity = 0.9; rim.intensity = 0.5; const l = new THREE.PointLight(0xffc890, 14, 11, 1.7); l.position.set(0, 3, 1.5); scene.add(l); scene.background.setHex(0x121b24); }
rifle.visible = false; scene.add(rifle);
const crowd = new Crowd(scene, pack, 220, { low: !!process.env.LOWQ, flatFar: !!process.env.LOWQ }); if (process.env.LOD) crowd.lodDist = +process.env.LOD; if (process.env.LO) crowd.lodDist = 0;
if (mode === "bench") {
  const n = +(rest[0] ?? 150), pool = ["drifter_a", "drifter_b", "drifter_c", "drifter_a", "drifter_b", "drifter_c", "skitter", "blister", "listener", "slab", "gob", "crier"], cam = new THREE.PerspectiveCamera(40, W / H, 0.5, 140); cam.position.set(0, process.env.CLOSE ? 2.6 : 13, process.env.CLOSE ? 5 : 9.5); cam.lookAt(0, 0.6, 0); crowd.lodDist = process.env.LOWQ ? 0 : +(process.env.NEAR ?? 3);
  if (process.env.LOWQ) { r.shadowMap.enabled = false; } const px = new Uint8Array(4), T = [];
  for (let f = 0; f < 26; f++) {
    const t0 = process.hrtime.bigint(); crowd.begin(f / 30); for (let i = 0; i < n; i++) { const a = i * 2.4, q = 1.2 + Math.sqrt(i) * 0.62; crowd.add(pool[i % 12], Math.cos(a) * q, 0, Math.sin(a) * q * 0.8, -a, i % 3 ? "walk" : "rush", f / 30 + i, { tint: 0x8fa0a8, scale: 0.95 + ((i * 37) % 13) / 100 }); } crowd.add("mara", 0, 0, 0, 0.6, "run", f / 30, { upper: "aim", timeU: 0, twist: 0.4 }); crowd.end();
    r.clear(); r.render(scene, cam); gl.finish(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); if (f > 5) T.push(Number(process.hrtime.bigint() - t0) / 1e6);
  }
  T.sort((a, b) => a - b); console.log(`crowd of ${n}: ${r.info.render.calls} calls, ${r.info.render.triangles} triangles, median ${T[T.length >> 1].toFixed(1)} ms, ${W}x${H}`); console.log("programs", r.info.programs.map((p) => p.name || p.cacheKey.slice(0, 20)).join(" ")); if (out !== "-") { const m = r.info.programs.find((p) => /crowd[LS]/.test(p.cacheKey)); fs.writeFileSync(out, gl.getShaderSource(m.vertexShader) + "\n//====\n" + gl.getShaderSource(m.fragmentShader)); } process.exit(0);
}
r.setScissorTest(true); r.clear();
for (const c of cells) {
  crowd.begin(1.3); c.draw(crowd); crowd.end();
  const cam = c.cam(c.w / c.h); r.setViewport(c.x * SS, (H - c.y - c.h) * SS, c.w * SS, c.h * SS); r.setScissor(c.x * SS, (H - c.y - c.h) * SS, c.w * SS, c.h * SS); r.render(scene, cam);
}
const e = gl.getError(); if (e) console.log("gl error", e);
const buf = new Uint8Array(W * SS * H * SS * 4); gl.readPixels(0, 0, W * SS, H * SS, gl.RGBA, gl.UNSIGNED_BYTE, buf);
const png = new PNG({ width: W, height: H });
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) for (let k = 0; k < 4; k++) { let s = 0; for (let j = 0; j < SS; j++) for (let i = 0; i < SS; i++) s += buf[((H * SS - 1 - (y * SS + j)) * W * SS + x * SS + i) * 4 + k]; png.data[(y * W + x) * 4 + k] = k === 3 ? 255 : s / (SS * SS); }
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true }); fs.writeFileSync(out, PNG.sync.write(png)); console.log(out, W, H, "calls", r.info.render.calls);
process.exit(0);
