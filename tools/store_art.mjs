/* App icon, splash and store pictures. The bell is modeled here, the scene behind the title is the game's own (public/assets/pic).
   All:  xvfb-run -a -s "-ac -screen 0 1280x1024x24" node tools/store_art.mjs
   Look: ... node tools/store_art.mjs --look /tmp   (icon only, in several sizes)
   BIG=folder may point at a folder with larger versions of the place and people pictures. */
import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), ".."), T = createRequire("/home/user/tools/gl/package.json"), createGL = T("gl"), { createCanvas, ImageData, loadImage, GlobalFonts } = T("@napi-rs/canvas"), THREE = await import("three");
const FEATURE = [["foe_drifter", 848, 505, 300, 0.35], ["foe_crier", 930, 520, 330, 0.15], ["ringer_mara", 655, 540, 430]]; // picture, middle, foot, height, how dark
const S = 1024, SS = 2, N = S * SS, TAU = Math.PI * 2;
const gl = createGL(N, N, { preserveDrawingBuffer: true, antialias: true, alpha: true, premultipliedAlpha: true, createWebGL2Context: true });
const r = new THREE.WebGLRenderer({ canvas: { width: N, height: N, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => gl }, context: gl, alpha: true, premultipliedAlpha: true });
r.setSize(N, N, false); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.12; r.setClearColor(0, 0);
const tex = (cv, srgb = true) => { const d = cv.getContext("2d").getImageData(0, 0, cv.width, cv.height).data, t = new THREE.DataTexture(new Uint8Array(d.buffer.slice(0)), cv.width, cv.height); t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8; t.needsUpdate = true; return t; };
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

const env = (() => { const s = new THREE.Scene(), box = (c, i, x, y, z, w, h, d) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i) })); m.position.set(x, y, z); s.add(m); }; s.add(new THREE.Mesh(new THREE.SphereGeometry(20, 24, 12), new THREE.MeshBasicMaterial({ color: 0x3a4a44, side: THREE.BackSide }))); box(0x24382c, 1, 0, -9, 0, 30, 1, 30); box(0xffe2b0, 9, -8, 8, 6, 6, 7, 1); box(0xffd090, 3, -10, 0, 5, 1, 9, 3); box(0xb0f0d0, 5, 10, 3, -3, 2, 12, 4); box(0xfff0d8, 2.4, 0, 12, 0, 9, 1, 8); return new THREE.PMREMGenerator(r).fromScene(s, 0.02).texture; })();
/** the outside of the bell, rim first */
const OUT = [[1.0, 0], [1.03, 0.03], [1.035, 0.09], [0.99, 0.17], [0.9, 0.29], [0.8, 0.45], [0.715, 0.64], [0.66, 0.84], [0.625, 1.02], [0.58, 1.16], [0.48, 1.27], [0.32, 1.335], [0.0, 1.36]].map(([x, y]) => new THREE.Vector2(x, y));
const curve = (P, n) => { const c = new THREE.SplineCurve(P); return c.getPoints(n); };
const CRACK = [[0.0, 0], [0.018, 0.12], [-0.012, 0.2], [0.02, 0.3], [0.0, 0.4], [0.026, 0.5], [0.01, 0.6], [0.03, 0.7]], PHI = 0.3, CU = PHI / TAU + 0.5; // where the crack is: turned a little to the right of the front
function skin() { // around the bell is x, up the bell is y
  const w = 2048, h = 1024, a = createCanvas(w, h), c = a.getContext("2d"), hole = createCanvas(w, h), k = hole.getContext("2d");
  c.fillStyle = "#e0a04a"; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) { const x = rnd() * w, y = rnd() * h, q = 20 + rnd() * 120, g = c.createRadialGradient(x, y, 0, x, y, q), t = rnd(); g.addColorStop(0, t < 0.45 ? "rgba(84,132,104,.20)" : t < 0.75 ? "rgba(90,50,20,.22)" : "rgba(255,220,150,.16)"); g.addColorStop(1, "rgba(0,0,0,0)"); c.fillStyle = g; c.fillRect(x - q, y - q, q * 2, q * 2); }
  for (const [y, t] of [[0.2, 12], [0.235, 6], [0.66, 7], [0.69, 12]]) { c.fillStyle = "rgba(60,32,10,.62)"; c.fillRect(0, y * h, w, t); c.fillStyle = "rgba(255,226,160,.5)"; c.fillRect(0, y * h + t, w, 4); }
  k.fillStyle = "#fff"; k.fillRect(0, 0, w, h);
  const line = (ctx, wide, color) => { ctx.fillStyle = color; ctx.beginPath(); CRACK.forEach(([x, y], i) => ctx[i ? "lineTo" : "moveTo"]((CU + x - wide * (1 - y / 0.7)) * w, y * h)); [...CRACK].reverse().forEach(([x, y]) => ctx.lineTo((CU + x + wide * (1 - y / 0.7)) * w, y * h)); ctx.fill(); };
  c.lineJoin = "miter"; line(c, 0.034, "rgba(70,34,12,.5)"); line(c, 0.026, "#4a2610"); line(k, 0.019, "#000");
  const twig = (ctx, wd, color) => { ctx.strokeStyle = color; ctx.lineWidth = wd; for (const L of [[[0.018, 0.12], [0.045, 0.17], [0.05, 0.23]], [[0.02, 0.3], [-0.02, 0.36], [-0.03, 0.44]], [[0.026, 0.5], [0.055, 0.55]]]) { ctx.beginPath(); L.forEach(([x, y], i) => ctx[i ? "lineTo" : "moveTo"]((CU + x) * w, y * h)); ctx.stroke(); } };
  twig(c, 20, "#4a260e"); twig(k, 11, "#000");
  return { map: tex(a), alpha: tex(hole, false) };
}
function eye() { const w = 1024, a = createCanvas(w, w), c = a.getContext("2d"), m = w / 2; const g = c.createRadialGradient(m, m, 0, m, m, m * 0.98); [[0, "#f6ffb0"], [0.34, "#e4f56a"], [0.62, "#a9d23a"], [0.82, "#5f9a22"], [0.93, "#1f3d12"], [1, "#0a1408"]].forEach(([t, q]) => g.addColorStop(t, q)); c.fillStyle = g; c.fillRect(0, 0, w, w);
  for (let i = 0; i < 130; i++) { const an = rnd() * TAU, r0 = m * (0.3 + rnd() * 0.2), r1 = m * (0.62 + rnd() * 0.26); c.strokeStyle = rnd() < 0.5 ? "rgba(48,92,20,.5)" : "rgba(250,255,190,.42)"; c.lineWidth = 3 + rnd() * 6; c.beginPath(); c.moveTo(m + Math.cos(an) * r0, m + Math.sin(an) * r0); c.lineTo(m + Math.cos(an) * r1, m + Math.sin(an) * r1); c.stroke(); }
  c.fillStyle = "#0a1008"; c.beginPath(); c.ellipse(m, m, m * 0.17, m * 0.62, 0, 0, TAU); c.fill(); return a; }
function scene() {
  const s = new THREE.Scene(), g = new THREE.Group(); s.environment = env; s.environmentIntensity = 0.95; s.add(g);
  const k = skin(), out = curve(OUT, 90), brass = new THREE.MeshStandardMaterial({ map: k.map, alphaMap: k.alpha, alphaTest: 0.5, metalness: 0.92, roughness: 0.27, side: THREE.DoubleSide });
  const body = new THREE.Mesh(new THREE.LatheGeometry(out, 160, Math.PI), brass); g.add(body);
  const inner = new THREE.Mesh(new THREE.LatheGeometry(out.map((p) => new THREE.Vector2(Math.max(0, p.x * 0.9 - 0.005), Math.max(0.0, p.y * 0.93))), 128), new THREE.MeshLambertMaterial({ color: 0x2a2010, side: THREE.DoubleSide })); g.add(inner);
  const plain = new THREE.MeshStandardMaterial({ color: 0xd9984a, metalness: 0.92, roughness: 0.25 }), lip = new THREE.Mesh(new THREE.TorusGeometry(0.965, 0.062, 20, 160, TAU - 0.2), plain); lip.rotation.x = Math.PI / 2; lip.rotation.z = -PHI + Math.PI / 2 + 0.1; g.add(lip); g.userData.lip = lip;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.068, 20, 60), plain); ring.position.y = 1.53; g.add(ring); const knob = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.24, 0.12, 40), plain); knob.position.y = 1.37; g.add(knob);
  const L = (c, i, x, y, z) => { const l = new THREE.DirectionalLight(c, i); l.position.set(x, y, z); s.add(l); }; L(0xffdca8, 3.2, -4, 6, 6); L(0x8fe0b8, 2.4, 6, 2, -4); L(0xffe8c8, 0.8, 2, -3, 6);
  const glow = new THREE.PointLight(0xc8f050, 1.7, 4, 1.6); glow.position.set(0, 0.0, 0.35); g.add(glow);
  return { s, g };
}
/** draws the bell, then the eye in the mouth of it, on a clear background. fill: share of the square */
function bell(fill) {
  const { s, g } = scene(), cam = new THREE.PerspectiveCamera(24, 1, 0.1, 50); g.rotation.set(-0.62, 0, 0.0); g.rotation.z = 0.16; g.updateMatrixWorld(true);
  cam.position.set(0, 0.62, 7); cam.lookAt(0, 0.62, 0); cam.updateMatrixWorld(); const pts = []; for (const p of curve(OUT, 40)) for (let i = 0; i < 48; i++) pts.push(new THREE.Vector3(p.x * Math.cos((i / 48) * TAU), p.y, p.x * Math.sin((i / 48) * TAU)).applyMatrix4(g.matrixWorld).project(cam)); for (let i = 0; i < 24; i++) pts.push(new THREE.Vector3(0.27 * Math.cos((i / 24) * TAU), 1.53 + 0.27 * Math.sin((i / 24) * TAU), 0).applyMatrix4(g.matrixWorld).project(cam));
  const x0 = Math.min(...pts.map((p) => p.x)), x1 = Math.max(...pts.map((p) => p.x)), y0 = Math.min(...pts.map((p) => p.y)), y1 = Math.max(...pts.map((p) => p.y)), k = (2 * fill) / Math.max(x1 - x0, y1 - y0), size = N / k, cx = ((x0 + x1) / 4 + 0.5) * N, cy = (0.5 - (y0 + y1) / 4) * N;
  cam.setViewOffset(N, N, cx - size / 2, cy - size / 2, size, size); cam.updateProjectionMatrix(); r.clear(); r.render(s, cam);
  const b = new Uint8Array(N * N * 4); gl.readPixels(0, 0, N, N, gl.RGBA, gl.UNSIGNED_BYTE, b); const d = new Uint8ClampedArray(N * N * 4); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = ((N - 1 - y) * N + x) * 4, o = (y * N + x) * 4, A = b[i + 3]; for (let q = 0; q < 3; q++) d[o + q] = A ? Math.min(255, (b[i + q] * 255) / A) : 0; d[o + 3] = A; }
  const big = createCanvas(N, N); big.getContext("2d").putImageData(new ImageData(d, N, N), 0, 0);
  const c0 = new THREE.Vector3(0, -0.02, 0).applyMatrix4(g.matrixWorld).project(cam), c1 = new THREE.Vector3(1, -0.02, 0).applyMatrix4(g.matrixWorld).project(cam), at = { x: (c0.x / 2 + 0.5) * S, y: (0.5 - c0.y / 2) * S, R: Math.hypot(c1.x - c0.x, c1.y - c0.y) * 0.5 * S };
  const cv = createCanvas(S, S), c = cv.getContext("2d"); c.imageSmoothingQuality = "high"; c.drawImage(big, 0, 0, S, S);
  const e = at.R * 0.47, ey = at.y + at.R * 0.02, halo = c.createRadialGradient(at.x, ey, e * 0.6, at.x, ey, e * 2.1); halo.addColorStop(0, "rgba(190,235,70,.75)"); halo.addColorStop(0.5, "rgba(140,200,50,.24)"); halo.addColorStop(1, "rgba(120,180,40,0)");
  c.save(); c.globalCompositeOperation = "source-atop"; c.fillStyle = halo; c.fillRect(0, 0, S, S); c.restore();
  c.save(); c.beginPath(); c.arc(at.x, ey, e, 0, TAU); c.clip(); c.drawImage(eye(), at.x - e, ey - e, e * 2, e * 2); const sh = c.createLinearGradient(0, ey - e, 0, ey + e); sh.addColorStop(0, "rgba(6,12,4,.62)"); sh.addColorStop(0.42, "rgba(6,12,4,0)"); c.fillStyle = sh; c.fillRect(at.x - e, ey - e, e * 2, e * 2); c.fillStyle = "rgba(255,255,240,.92)"; c.beginPath(); c.ellipse(at.x - e * 0.36, ey - e * 0.36, e * 0.15, e * 0.1, -0.6, 0, TAU); c.fill(); c.restore();
  return { cv, at, e };
}
function enamel(w, h = w) { const cv = createCanvas(w, h), c = cv.getContext("2d"), g = c.createRadialGradient(w * 0.42, h * 0.34, 0, w * 0.5, h * 0.5, Math.max(w, h) * 0.74); g.addColorStop(0, "#2f6a56"); g.addColorStop(0.45, "#1d4a3d"); g.addColorStop(1, "#0c211d"); c.fillStyle = g; c.fillRect(0, 0, w, h); return cv; }
const rays = (cv, x, y) => { const c = cv.getContext("2d"), w = cv.width; c.save(); for (const [q, a] of [[0.42, 0.2], [0.54, 0.13], [0.66, 0.08]]) { c.strokeStyle = `rgba(232,196,120,${a})`; c.lineWidth = w * 0.012; c.beginPath(); c.arc(x, y, w * q, 0, TAU); c.stroke(); } c.restore(); };
const put = (f, cv) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, cv.toBuffer("image/png")); };
const scaled = (cv, w, h = w) => { let s = cv; while (s.width / 2 >= w) { const t = createCanvas(s.width / 2, s.height / 2), c = t.getContext("2d"); c.imageSmoothingQuality = "high"; c.drawImage(s, 0, 0, t.width, t.height); s = t; } const o = createCanvas(w, h), c = o.getContext("2d"); c.imageSmoothingQuality = "high"; c.drawImage(s, 0, 0, w, h); return o; };
const over = (...L) => { const o = createCanvas(S, S), c = o.getContext("2d"); for (const l of L) c.drawImage(l, 0, 0, S, S); return o; };
const cut = (cv, round) => { const o = createCanvas(S, S), c = o.getContext("2d"); c.beginPath(); round ? c.arc(S / 2, S / 2, S / 2, 0, TAU) : c.roundRect(0, 0, S, S, S * 0.2); c.clip(); c.drawImage(cv, 0, 0); return o; };
const shade = (cv) => { const o = createCanvas(S, S), c = o.getContext("2d"); c.shadowColor = "rgba(2,10,8,.62)"; c.shadowBlur = 46; c.shadowOffsetY = 20; c.drawImage(cv, 0, 0); return o; };

const back = enamel(S); rays(back, S / 2, S * 0.56); const store = over(back, shade(bell(0.8).cv)), look = process.argv.indexOf("--look");
if (look > 0) { const o = createCanvas(1500, 1024), c = o.getContext("2d"); c.fillStyle = "#777"; c.fillRect(0, 0, 1500, 1024); c.drawImage(store, 0, 0); let y = 10; for (const n of [192, 96, 72, 48]) { c.drawImage(scaled(cut(store, false), n), 1050, y); c.drawImage(scaled(cut(store, true), n), 1260, y); y += n + 20; } put(path.join(process.argv[look + 1], "icon_look.png"), o); process.exit(0); }
const RES = path.join(ROOT, "android/app/src/main/res"), fore = shade(bell(0.56).cv), splash = shade(bell(0.52).cv);
const mono = (() => { const b = bell(0.56), o = createCanvas(S, S), c = o.getContext("2d"); c.drawImage(b.cv, 0, 0); c.globalCompositeOperation = "source-in"; c.fillStyle = "#fff"; c.fillRect(0, 0, S, S); c.globalCompositeOperation = "destination-out"; c.beginPath(); c.ellipse(b.at.x, b.at.y, b.at.R * 0.9, b.at.R * 0.53, -0.16, 0, TAU); c.fill(); c.globalCompositeOperation = "source-over"; c.fillStyle = "#fff"; c.beginPath(); c.arc(b.at.x, b.at.y, b.e * 0.86, 0, TAU); c.fill(); c.globalCompositeOperation = "destination-out"; c.beginPath(); c.ellipse(b.at.x, b.at.y, b.e * 0.18, b.e * 0.6, 0, 0, TAU); c.fill(); return o; })();
for (const [d, k] of [["mdpi", 1], ["hdpi", 1.5], ["xhdpi", 2], ["xxhdpi", 3], ["xxxhdpi", 4]]) { const D = path.join(RES, `mipmap-${d}`); put(`${D}/ic_launcher.png`, scaled(cut(store, false), 48 * k)); put(`${D}/ic_launcher_round.png`, scaled(cut(store, true), 48 * k)); put(`${D}/ic_launcher_background.png`, scaled(back, 108 * k)); put(`${D}/ic_launcher_foreground.png`, scaled(fore, 108 * k)); put(`${D}/ic_launcher_monochrome.png`, scaled(mono, 108 * k)); put(`${D}/ic_splash.png`, scaled(splash, 288 * k)); }
put(path.join(ROOT, "store/icon-512.png"), scaled(store, 512));
await feature(bell(0.94).cv);
async function feature(b) {
  const W = 1024, H = 500, o = createCanvas(W, H), c = o.getContext("2d"), dir = [process.env.BIG, path.join(ROOT, "public/assets/pic")].filter(Boolean), pic = async (n) => loadImage(dir.map((d) => path.join(d, n + ".webp")).find((f) => fs.existsSync(f)));
  const font = T.resolve("@napi-rs/canvas"); void font; const F = path.join(ROOT, "node_modules/@fontsource/bitter/files"), ff = fs.readdirSync(F).find((f) => /latin-800-normal\.woff2$/.test(f) && !/ext/.test(f)) ?? fs.readdirSync(F).find((f) => /^bitter-latin-700-normal\.woff2$/.test(f)); GlobalFonts.registerFromPath(path.join(F, ff), "BitterX");
  c.imageSmoothingQuality = "high"; const bg = await pic("place_oldtown"), k = Math.max(W / bg.width, H / bg.height) * 1.02; c.drawImage(bg, (W - bg.width * k) / 2, (H - bg.height * k) / 2, bg.width * k, bg.height * k);
  c.fillStyle = "rgba(10,26,24,.38)"; c.fillRect(0, 0, W, H); let g = c.createLinearGradient(0, 0, W, 0); g.addColorStop(0, "rgba(8,22,19,.94)"); g.addColorStop(0.42, "rgba(8,22,19,.7)"); g.addColorStop(0.75, "rgba(8,22,19,.08)"); c.fillStyle = g; c.fillRect(0, 0, W, H); g = c.createLinearGradient(0, H * 0.55, 0, H); g.addColorStop(0, "rgba(6,16,14,0)"); g.addColorStop(1, "rgba(6,16,14,.85)"); c.fillStyle = g; c.fillRect(0, 0, W, H);
  const who = async (n, x, foot, h, dark = 0) => { const p = await pic(n), w = (p.width / p.height) * h, t = createCanvas(Math.ceil(w), h), q = t.getContext("2d"); q.imageSmoothingQuality = "high"; q.drawImage(p, 0, 0, w, h); if (dark) { q.globalCompositeOperation = "source-atop"; q.fillStyle = `rgba(8,24,20,${dark})`; q.fillRect(0, 0, w, h); } c.drawImage(t, x - w / 2, foot - h); };
  for (const a of FEATURE) await who(...a);
  c.save(); c.shadowColor = "rgba(0,0,0,.6)"; c.shadowBlur = 30; c.shadowOffsetY = 12; c.drawImage(b, 36, 52, 250, 250); c.restore();
  c.textBaseline = "alphabetic"; c.font = "104px BitterX"; c.shadowColor = "rgba(0,0,0,.7)"; c.shadowBlur = 18; c.shadowOffsetY = 5; g = c.createLinearGradient(0, 320, 0, 410); g.addColorStop(0, "#f6d79a"); g.addColorStop(0.5, "#dca050"); g.addColorStop(1, "#b87430"); c.fillStyle = g; c.fillText("Deadbell", 44, 402); c.font = "30px BitterX"; c.fillStyle = "#f2e8d8"; c.fillText("The dead hunt by sound", 50, 448);
  fs.writeFileSync(path.join(ROOT, "store/feature-1024x500.jpg"), o.toBuffer("image/jpeg", 94)); // the store takes no see-through banner
}
