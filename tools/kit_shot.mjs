/* Contact sheets of the model kit, drawn with the game's own material.
   xvfb-run -a -s "-ac -screen 0 1280x1024x24" node tools/kit_shot.mjs OUT.png --names a,b,c [--view close|game] [--cell 300] [--cols 6] [--back] */
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const need = createRequire("/home/user/tools/gl/index.js"), here = createRequire(root + "/package.json");
const createGL = need("gl"), { createCanvas, ImageData } = need("@napi-rs/canvas");
const esbuild = createRequire(here.resolve("vite"))("esbuild");
const tmp = path.join(root, "node_modules/.kitshot"); fs.mkdirSync(tmp, { recursive: true });
esbuild.buildSync({ entryPoints: [root + "/src/render/pack.ts"], bundle: true, format: "esm", outfile: tmp + "/pack.mjs", external: ["three"] });
const THREE = await import("three");
const { parsePack, kitMaterial, kitUniforms } = await import(pathToFileURL(tmp + "/pack.mjs").href);

const av = process.argv.slice(2), out = av[0];
const opt = (k, d) => { const i = av.indexOf("--" + k); return i < 0 ? d : av[i + 1]; };
const kit = (opt("pack", root + "/public/assets/kit"));
const b = fs.readFileSync(kit + ".bin");
const pack = parsePack(JSON.parse(fs.readFileSync(kit + ".json")), b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
let names = opt("names", "").split(",").filter(Boolean);
if (opt("match")) names = pack.names.filter((n) => new RegExp(opt("match")).test(n));
const view = opt("view", "close");
const TINTS = [0xb5493a, 0x3d7a99, 0xc9a13b, 0x5f8a55, 0xd4cfc2, 0x7a5c86];

function renderer(W, H) {
  const gl = createGL(W, H, { preserveDrawingBuffer: true, antialias: true, createWebGL2Context: true });
  const r = new THREE.WebGLRenderer({ canvas: { width: W, height: H, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => gl }, context: gl });
  r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
  r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.15;
  return { r, gl };
}
function pixels(gl, W, H) {
  const px = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px);
  const o = new Uint8ClampedArray(W * H * 4);
  for (let y = 0; y < H; y++) o.set(px.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4);
  return new ImageData(o, W, H);
}
function lights(s, span) {
  s.add(new THREE.HemisphereLight(0x8fb2cc, 0x4a4238, 1.5));
  const moon = new THREE.DirectionalLight(0xa9c4ea, 1.7); moon.position.set(-5, 9, 3).multiplyScalar(span / 6); moon.castShadow = true;
  moon.shadow.mapSize.set(2048, 2048); const c = moon.shadow.camera; c.left = c.bottom = -span; c.right = c.top = span; c.far = span * 6; moon.shadow.bias = -0.0008; moon.shadow.normalBias = 0.02;
  const warm = new THREE.DirectionalLight(0xffb070, 1.5); warm.position.set(6, 5, 5);
  s.add(moon, warm);
}
const mat = kitMaterial();
const mk = (n, i) => {
  const m = new THREE.InstancedMesh(pack.geometry(n), mat, 1);
  m.setMatrixAt(0, new THREE.Matrix4()); m.setColorAt(0, new THREE.Color(TINTS[i % TINTS.length])); m.castShadow = m.receiveShadow = true; m.frustumCulled = false;
  return m;
};
function man() {
  const g = new THREE.Group(), a = new THREE.MeshStandardMaterial({ color: 0xc8925a, roughness: 0.8 });
  const t = new THREE.Mesh(new THREE.CapsuleGeometry(0.25, 0.95, 4, 10), a); t.position.y = 0.75;
  const h = new THREE.Mesh(new THREE.SphereGeometry(0.17, 12, 8), a); h.position.y = 1.6; g.add(t, h); g.traverse((o) => { o.castShadow = true; }); return g;
}
if (view === "close") {
  const cell = +opt("cell", 300), cols = Math.min(names.length, +opt("cols", 6)), rows = Math.ceil(names.length / cols);
  const { r, gl } = renderer(cell, cell), cv = createCanvas(cols * cell, rows * (cell + 20)), cx = cv.getContext("2d");
  cx.fillStyle = "#20262b"; cx.fillRect(0, 0, cv.width, cv.height); cx.font = "14px sans-serif";
  names.forEach((n, i) => {
    const s = new THREE.Scene(); s.background = new THREE.Color(0x39464e);
    const g = pack.geometry(n), c = g.boundingBox.getCenter(new THREE.Vector3()), R = g.boundingSphere.radius;
    lights(s, R * 2.2);
    s.add(mk(n, i));
    const held = c.y < 0.35 && R < 0.7 && g.boundingBox.min.y < -0.01;
    if (!held) { const p = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ color: 0x6a6f68, roughness: 0.95 })); p.rotation.x = -Math.PI / 2; p.position.y = -0.001; p.receiveShadow = true; s.add(p); }
    const cam = new THREE.PerspectiveCamera(30, 1, R * 0.1, 200), el = +opt("el", 28) * Math.PI / 180, az = (+opt("az", 32) + (av.includes("--back") ? 180 : 0)) * Math.PI / 180, d = R / Math.sin(15 * Math.PI / 180) * +opt("fit", 0.92);
    cam.position.set(c.x + d * Math.cos(el) * Math.sin(az), c.y + d * Math.sin(el), c.z + d * Math.cos(el) * Math.cos(az)); cam.lookAt(c);
    r.render(s, cam);
    const X = (i % cols) * cell, Y = Math.floor(i / cols) * (cell + 20);
    const t = createCanvas(cell, cell); t.getContext("2d").putImageData(pixels(gl, cell, cell), 0, 0); cx.drawImage(t, X, Y);
    const sz = pack.size(n); cx.fillStyle = "#fff"; cx.fillText(`${n}  ${sz.x.toFixed(1)}x${sz.y.toFixed(1)}x${sz.z.toFixed(1)}  ${pack.info(n).ni / 3}t`, X + 5, Y + cell + 15);
  });
  fs.writeFileSync(out, cv.toBuffer("image/png"));
} else if (view === "scene") {
  // a small street put together the way the game does it: instanced panels, tints, lamps, see-through walls
  const W = +opt("w", 1280), H = +opt("h", 960), { r, gl } = renderer(W, H), s = new THREE.Scene();
  s.background = new THREE.Color(0x0e1a22); s.fog = new THREE.Fog(0x142630, 16, 46);
  s.add(new THREE.HemisphereLight(0x6f96b5, 0x2a2a30, 1.05));
  const moon = new THREE.DirectionalLight(0x9fc0ee, 1.25); moon.position.set(-9, 18, 6); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048);
  Object.assign(moon.shadow.camera, { left: -18, right: 18, top: 18, bottom: -18, far: 60 }); moon.shadow.normalBias = 0.03; s.add(moon);
  const lots = {}; const put = (n, x, z, ry = 0, tint, y = 0, sc = 1) => (lots[n] ??= []).push([x, y, z, ry, tint, sc]);
  const g = new THREE.PlaneGeometry(80, 80, 160, 160); g.rotateX(-Math.PI / 2); const cc = [];
  for (let i = 0; i < g.attributes.position.count; i++) { const x = g.attributes.position.getX(i), z = g.attributes.position.getZ(i), road = z > 3.2 && z < 8.2, v = 0.9 + 0.2 * Math.random(); const c = new THREE.Color(road ? 0x4a4e52 : z > 8.2 && z < 9.7 || (z > 1.7 && z <= 3.2) ? 0x8a867c : 0x5e6b46).multiplyScalar(v); cc.push(c.r, c.g, c.b); }
  g.setAttribute("color", new THREE.Float32BufferAttribute(cc, 3)); const gm = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92 })); gm.receiveShadow = true; s.add(gm);
  const house = (x0, z0, w, d, skin, seed, door) => {
    const V = ["plain", "window", "plain", "lit", "window", "trim", "worn", "plain", "lit"]; let k = seed;
    const core = new THREE.Mesh(new THREE.BoxGeometry(w - 0.02, 2.68, d - 0.02), kitless); core.position.set(x0 + w / 2, 1.34, z0 + d / 2); core.castShadow = true; s.add(core);
    for (let i = 0; i < w; i++) { if (door !== i && door !== i - 1) put(`panel_${skin}_${V[k++ % 9]}`, x0 + i + 0.5, z0 + d, 0); put(`panel_${skin}_${V[k++ % 9]}`, x0 + i + 0.5, z0, Math.PI); }
    for (let i = 0; i < d; i++) { put(`panel_${skin}_${V[k++ % 9]}`, x0, z0 + i + 0.5, -Math.PI / 2); put(`panel_${skin}_${V[k++ % 9]}`, x0 + w, z0 + i + 0.5, Math.PI / 2); }
    for (const [a, b] of [[0, 0], [w, 0], [0, d], [w, d]]) put("corner_post", x0 + a, z0 + b);
    if (door !== undefined) put("door_frame", x0 + door + 1, z0 + d + 0.05);
    return [x0, z0, w, d];
  };
  const kitless = new THREE.MeshStandardMaterial({ color: 0x59656c, roughness: 0.9 });
  house(-11, -4.5, 7, 5, "brick", 0, 3); house(-2, -4.5, 6, 5, "shop", 3); house(6, -4.5, 6, 5, "plaster", 5, 2); house(-10, 10.5, 6, 4, "siding", 2); house(1, 10.5, 7, 4, "concrete", 6);
  put("ac", -9, -2.5, 0, 0, 2.7); put("chimney", -6, -3.4, 0, 0, 2.7); put("skylight", 1, -2, 0, 0, 2.7); put("tank", 9.6, -2.6, 0, 0, 2.7); put("dish", 7.4, -1, 0.6, 0, 2.7); put("roofvent", -1, -3, 0, 0, 2.7); put("antenna", -8, 12.5, 0, 0, 2.7); put("ac", 5, 12.6, 0, 0, 2.7);
  put("car_a", -6.5, 4.6, 0.06, 0x3d7a99); put("car_b", 7.6, 4.7, Math.PI + 0.05, 0xc9a13b); put("car_c", 1.5, 7.1, 0.5, 0xb5493a);
  put("lamp_street", -3.2, 2.7, -Math.PI / 2); put("lamp_street", 5.2, 2.7, -Math.PI / 2); put("lamp_street", -1.0, 9.0, Math.PI / 2);
  put("bench", -0.2, 2.2); put("planter", 1.6, 2.2); put("phonebox", 4.6, 1.6, 0.0); put("newsstand", -4, 1.5, 0.1); put("bin", 5.6, 1.4, 0.2); put("trashbags", 5.4, 0.2, 1); put("hydrant", -8.6, 2.8); put("mailbox", 11.6, 2.6, 0);
  put("drum", 3.4, 3.7); put("drum", 4.0, 4.1, 1); put("crate", -9.8, 1.5, 0.3); put("barrel", -10.8, 1.6); put("firebarrel", -0.6, 5.2); put("jersey", -2.4, 6.9, 0.2); put("jersey", -3.5, 7.1, 0.05); put("sandbags", -1.6, 6.5, 0.4); put("market_stall", -8.2, 9.0, Math.PI); put("cafe_table", 2.4, 9.1, 0.4); put("sign_post", 9.4, 9.0); put("rubble", 7, 8.8, 1); put("cache_find", 0.8, 5.6, -0.3); put("bollard", -5, 9); put("bollard", -5.9, 9); put("tree_oak", 11.5, 11, 0); put("bush", 9.8, 10.6); put("hedge", 9.6, 12); put("hedge", 9.6, 13);
  for (const [n, L] of Object.entries(lots)) {
    const m = new THREE.InstancedMesh(pack.geometry(n), mat, L.length), M = new THREE.Matrix4(), q = new THREE.Quaternion();
    L.forEach(([x, y, z, ry, t, sc], i) => { m.setMatrixAt(i, M.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), ry), new THREE.Vector3(sc, sc, sc))); m.setColorAt(i, new THREE.Color(t || 0xffffff)); });
    m.castShadow = m.receiveShadow = true; m.frustumCulled = false; s.add(m);
  }
  for (const [x, y, z, c, p, d] of [[-3.2, 3.2, 3.4, 0xffb062, 26, 10], [5.2, 3.2, 3.4, 0xffb062, 26, 10], [-1, 3.2, 8.3, 0xffb062, 26, 10], [-0.6, 1.3, 5.2, 0xff7a2a, 14, 7], [1, 1.4, 1.5, 0xffa850, 7, 5]]) { const l = new THREE.PointLight(c, p, d, 1.7); l.position.set(x, y, z); s.add(l); }
  const px = +opt("px", 0.6), pz = +opt("pz", 6.2), m0 = man(); m0.position.set(px, 0, pz); s.add(m0);
  const cam = new THREE.PerspectiveCamera(38, W / H, 0.5, 200), dist = +opt("dist", 17), el = 55 * Math.PI / 180;
  cam.position.set(px, dist * Math.sin(el), pz + dist * Math.cos(el)); cam.lookAt(px, 0.5, pz - 0.6);
  kitUniforms.uPlayer.value.set(px, 0, pz); kitUniforms.uCam.value.copy(cam.position); kitUniforms.uFade.value = +opt("fade", 1); kitUniforms.uGlow.value = +opt("glow", 1.3);
  r.render(s, cam); const err = gl.getError(); if (err) console.log("gl error", err);
  const cv = createCanvas(W, H); cv.getContext("2d").putImageData(pixels(gl, W, H), 0, 0); fs.writeFileSync(out, cv.toBuffer("image/png"));
  console.log("calls", r.info.render.calls, "tris", r.info.render.triangles);
} else {
  const W = +opt("w", 1280), H = +opt("h", 960), { r, gl } = renderer(W, H);
  const s = new THREE.Scene(); s.background = new THREE.Color(0x1c2830); s.fog = new THREE.Fog(0x24323a, 22, 60);
  const span = +opt("span", 14); lights(s, span);
  const p = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), new THREE.MeshStandardMaterial({ color: 0x6d7068, roughness: 0.95 })); p.rotation.x = -Math.PI / 2; p.receiveShadow = true; s.add(p);
  const placed = []; let x = 0, z = 0, rowD = 0; const Wm = +opt("row", 14), gap = +opt("gap", 0.8);
  names.forEach((n, i) => {
    const sz = pack.size(n);
    if (x + sz.x > Wm) { x = 0; z += rowD + gap; rowD = 0; }
    const m = mk(n, i), bb = pack.geometry(n).boundingBox; m.position.set(x - bb.min.x, 0, z - bb.min.z); m.updateMatrixWorld(); s.add(m);
    placed.push([n, x + sz.x / 2, z + sz.z + 0.1]); x += sz.x + gap; rowD = Math.max(rowD, sz.z);
  });
  const D = z + rowD, mm = man(); mm.position.set(-0.9, 0, D * 0.6); s.add(mm);
  const cam = new THREE.PerspectiveCamera(35, W / H, 0.5, 200), dist = +opt("dist", 17), el = 55 * Math.PI / 180, c = new THREE.Vector3(Wm / 2 - 0.5, 0, D / 2);
  cam.position.set(c.x, dist * Math.sin(el), c.z + dist * Math.cos(el)); cam.lookAt(c);
  r.render(s, cam); const cv = createCanvas(W, H), cx = cv.getContext("2d"); cx.putImageData(pixels(gl, W, H), 0, 0);
  cx.font = "12px sans-serif"; cx.fillStyle = "#fff"; cx.textAlign = "center";
  if (!av.includes("--nolabel")) for (const [n, a, d] of placed) { const v = new THREE.Vector3(a, 0, d).project(cam); cx.fillText(n, (v.x + 1) / 2 * W, (1 - v.y) / 2 * H + 10); }
  fs.writeFileSync(out, cv.toBuffer("image/png"));
}
console.log(out); process.exit(0);
