/** Paints the whole floor of a zone into one texture: streets, paving, planks, grass, stains and wear. */
import { S, WALL, LOW, VOID, type Zone } from "../core/gen/zone";

type RGB = [number, number, number];
const T = 256, PPM_TILE = 32; // each tile covers 8 m
function prng(seed: number) { let s = seed >>> 0; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); }
/** tiling value noise */
function noiseTile(cells: number, seed: number): Float32Array {
  const r = prng(seed), g = new Float32Array(cells * cells); for (let i = 0; i < g.length; i++) g[i] = r();
  const o = new Float32Array(T * T), k = cells / T;
  for (let y = 0; y < T; y++) for (let x = 0; x < T; x++) { const u = x * k, v = y * k, xi = Math.floor(u), yi = Math.floor(v); let fx = u - xi, fy = v - yi; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); const x1 = (xi + 1) % cells, y1 = (yi + 1) % cells; const a = g[yi * cells + xi], b = g[yi * cells + x1], c = g[y1 * cells + xi], d = g[y1 * cells + x1]; o[y * T + x] = a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy; }
  return o;
}
let N: { a: Float32Array; b: Float32Array; c: Float32Array; d: Float32Array } | null = null;
const noises = () => (N ??= { a: noiseTile(8, 1), b: noiseTile(24, 2), c: noiseTile(64, 3), d: noiseTile(128, 4) });
const px = (o: Uint8Array, i: number, c: RGB, k: number) => { o[i * 3] = Math.max(0, Math.min(255, c[0] * k)); o[i * 3 + 1] = Math.max(0, Math.min(255, c[1] * k)); o[i * 3 + 2] = Math.max(0, Math.min(255, c[2] * k)); };
const mix = (a: RGB, b: RGB, t: number): RGB => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

const tiles = new Map<number, Uint8Array>();
function tile(s: number): Uint8Array {
  const hit = tiles.get(s); if (hit) return hit;
  const o = new Uint8Array(T * T * 3), { a, b, c, d } = noises(), r = prng(s * 77 + 5);
  const cell: number[] = []; for (let i = 0; i < 4096; i++) cell.push(r());
  for (let y = 0; y < T; y++) for (let x = 0; x < T; x++) {
    const i = y * T + x, n = a[i], m = b[i], f = c[i], g = d[i]; let k = 1, col: RGB = [128, 128, 128];
    switch (s) {
      case S.grass: col = mix([74, 88, 50], [108, 106, 60], n * 0.7 + m * 0.3); k = 0.72 + f * 0.34 + g * 0.3; if (g > 0.86) col = [142, 136, 76]; break;
      case S.asphalt: col = mix([74, 76, 82], [88, 86, 86], n); k = 0.86 + f * 0.12 + g * 0.2; break;
      case S.paving: { const gx = x % 32, row = Math.floor(y / 32), sx = (x + (row % 2) * 16) % 32, id = cell[(Math.floor((x + (row % 2) * 16) / 32) + row * 11) % 4096]; void gx; col = mix([136, 130, 120], [158, 148, 132], id); k = 0.84 + m * 0.18 + g * 0.1; if (sx < 1.5 || y % 32 < 1.5) k *= 0.62; else if (sx < 3 || y % 32 < 3) k *= 1.07; break; }
      case S.cobble: { const row = Math.floor(y / 12.8), ox = (row % 2) * 6.4, q = Math.floor((x + ox) / 12.8), lx = (x + ox) % 12.8 - 6.4, ly = (y % 12.8) - 6.4, id = cell[(q + row * 23) % 4096], e = Math.max(Math.abs(lx), Math.abs(ly)) + f * 1.6; col = mix([104, 100, 100], [138, 126, 114], id); k = 0.9 + g * 0.14 - (lx + ly) * 0.012; if (e > 5.7) { col = [58, 58, 56]; k = 0.8 + g * 0.3; } break; }
      case S.wood: { const p = Math.floor(y / 8), id = cell[p % 64], sx = (x + Math.floor(id * 256)) % 128; col = mix([112, 78, 50], [152, 108, 70], id); k = 0.82 + noises().b[((y * 3) % T) * T + ((x >> 2) % T)] * 0.3 + g * 0.06; if (y % 8 < 1 || sx < 1) k *= 0.5; break; }
      case S.tile: { const q = Math.floor(x / 32) + Math.floor(y / 32) * 8, lx = x % 32, ly = y % 32, ch = (Math.floor(x / 32) + Math.floor(y / 32)) % 2; col = ch ? [172, 164, 150] : [142, 140, 138]; k = 0.92 + cell[q % 4096] * 0.12 + m * 0.08; if (lx < 1.2 || ly < 1.2) k *= 0.66; break; }
      case S.dirt: col = mix([112, 88, 62], [134, 108, 78], n); k = 0.78 + f * 0.24 + g * 0.18; break;
      case S.gravel: col = mix([112, 108, 102], [134, 124, 112], m); k = 0.62 + g * 0.6; break;
      case S.concrete: { col = mix([124, 124, 122], [142, 138, 130], n); k = 0.88 + f * 0.1 + g * 0.1; if (x % 128 < 1.4 || y % 128 < 1.4) k *= 0.66; break; }
      case S.water: col = mix([26, 58, 66], [34, 74, 80], m); k = 0.9 + f * 0.2; break;
      case S.mud: col = [92, 74, 56]; k = 0.8 + f * 0.3; break;
      default: col = [166, 146, 110]; k = 0.86 + g * 0.2;
    }
    px(o, i, col, k);
  }
  tiles.set(s, o); return o;
}

export interface Canvasish { width: number; height: number; getContext(k: "2d"): CanvasRenderingContext2D | null }
export function paintGround(z: Zone, make: (w: number, h: number) => Canvasish, ppm = 24): { canvas: Canvasish; ppm: number } {
  const W = Math.round(z.w * ppm), H = Math.round(z.h * ppm), cv = make(W, H), g = cv.getContext("2d")!;
  const im = g.createImageData(W, H), D = im.data, { a, b } = noises();
  // soft darkness beside walls and cover
  const occ = new Float32Array(z.w * z.h); for (let i = 0; i < occ.length; i++) occ[i] = z.solid[i] === WALL ? 1 : z.solid[i] === LOW ? 0.45 : 0;
  const at = (x: number, y: number) => (x < 0 || y < 0 || x >= z.w || y >= z.h ? 0.6 : occ[y * z.w + x]);
  const seed = z.spec.seed, off = seed % 199, k = PPM_TILE / ppm;
  const near = new Array(12).fill(null) as (Uint8Array | null)[]; for (let s = 0; s < 12; s++) near[s] = null;
  for (let y = 0; y < H; y++) {
    const wy = y / ppm;
    for (let x = 0; x < W; x++) {
      const wx = x / ppm, tx = Math.floor(x * k), ty = Math.floor(y * k), ti = (ty % T) * T + (tx % T);
      // wander the borders between surfaces so nothing looks like a grid
      const n1 = b[((ty + off) % T) * T + (tx % T)], n2 = b[(ty % T) * T + ((tx + 97) % T)];
      const cx0 = Math.floor(wx), cy0 = Math.floor(wy), base = z.surf[cy0 * z.w + cx0];
      const inside = z.room[cy0 * z.w + cx0] > 0 && !(z.solid[cy0 * z.w + cx0] === WALL);
      let cx = cx0, cy = cy0;
      if (!inside && base !== S.water) { cx = Math.min(z.w - 1, Math.max(0, Math.floor(wx + (n1 - 0.5) * 0.7))); cy = Math.min(z.h - 1, Math.max(0, Math.floor(wy + (n2 - 0.5) * 0.7))); if (z.room[cy * z.w + cx]) { cx = cx0; cy = cy0; } }
      const s = z.surf[cy * z.w + cx], t = (near[s] ??= tile(s));
      const big = a[(((ty >> 2) + off) % T) * T + ((tx >> 2) % T)];
      // shade next to walls, blended between cells
      const fx = wx - 0.5, fy = wy - 0.5, ix = Math.floor(fx), iy = Math.floor(fy), ux = fx - ix, uy = fy - iy;
      const o = (at(ix, iy) * (1 - ux) + at(ix + 1, iy) * ux) * (1 - uy) + (at(ix, iy + 1) * (1 - ux) + at(ix + 1, iy + 1) * ux) * uy;
      const sh = (0.84 + big * 0.3) * (1 - 0.5 * o), i = (y * W + x) * 4;
      D[i] = t[ti * 3] * sh; D[i + 1] = t[ti * 3 + 1] * sh; D[i + 2] = t[ti * 3 + 2] * sh; D[i + 3] = 255;
    }
  }
  g.putImageData(im, 0, 0);
  const r = prng(seed ^ 0x3311), P = (v: number) => v * ppm;
  const free = (x: number, y: number) => x > 0 && y > 0 && x < z.w && y < z.h && z.solid[Math.floor(y) * z.w + Math.floor(x)] !== WALL && z.solid[Math.floor(y) * z.w + Math.floor(x)] !== VOID;
  // street markings
  if (z.spec.biome === "rows" || z.spec.biome === "port" || z.spec.biome === "switchyard") {
    g.fillStyle = "rgba(214,196,140,.5)";
    for (let y = 2; y < z.h - 2; y++) for (let x = 2; x < z.w - 2; x++) {
      const c = (q: number, w: number) => (z.lane[w * z.w + q] === 2 && z.surf[w * z.w + q] === S.asphalt ? 1 : 0);
      if (!c(x, y)) continue; let u = 0, d = 0, l = 0, e = 0; while (u < 5 && y - u > 0 && c(x, y - u)) u++; while (d < 5 && y + d < z.h && c(x, y + d)) d++; while (l < 5 && x - l > 0 && c(x - l, y)) l++; while (e < 5 && x + e < z.w && c(x + e, y)) e++;
      if (l + e >= 9 && u + d < 9 && Math.abs(u - d) <= 0 && x % 3 < 1.5 && r() > 0.2) g.fillRect(P(x + 0.1), P(y + 0.5) - 1.5, P(0.9), 3); else if (u + d >= 9 && l + e < 9 && Math.abs(l - e) <= 0 && y % 3 < 1.5 && r() > 0.2) g.fillRect(P(x + 0.5) - 1.5, P(y + 0.1), 3, P(0.9));
    }
  }
  const blot = (x: number, y: number, R: number, col: string, n = 7) => { g.fillStyle = col; for (let i = 0; i < n; i++) { const q = r() * 6.283, d = r() * R * 0.7; g.beginPath(); g.ellipse(P(x + Math.cos(q) * d), P(y + Math.sin(q) * d), P(R * (0.2 + r() * 0.5)), P(R * (0.15 + r() * 0.4)), r() * 3, 0, 6.283); g.fill(); } };
  for (let i = 0; i < z.w * z.h * 0.018; i++) { const x = r() * z.w, y = r() * z.h; if (free(x, y)) blot(x, y, 0.5 + r() * 1.1, r() < 0.5 ? "rgba(20,24,24,.10)" : "rgba(60,44,28,.09)"); }
  // cracks
  g.lineCap = "round"; for (let i = 0; i < z.w * z.h * 0.012; i++) { let x = r() * z.w, y = r() * z.h; if (!free(x, y)) continue; const s = z.surf[Math.floor(y) * z.w + Math.floor(x)]; if (s === S.grass || s === S.wood || s === S.dirt || s === S.gravel) continue; g.strokeStyle = "rgba(16,18,18,.42)"; g.lineWidth = 1 + r(); g.beginPath(); g.moveTo(P(x), P(y)); let q = r() * 6.28; for (let k2 = 0; k2 < 6; k2++) { q += (r() - 0.5) * 1.4; x += Math.cos(q) * 0.35; y += Math.sin(q) * 0.35; g.lineTo(P(x), P(y)); } g.stroke(); }
  // leaves, paper, old blood
  const leaf = z.spec.biome === "pinewood" ? ["#8a6a3a", "#6f5a34", "#a5813f"] : ["#8c5a2c", "#a8743a", "#6d6a3a"];
  if (z.spec.biome !== "galleria") for (let i = 0; i < z.w * z.h * 0.22; i++) { const x = r() * z.w, y = r() * z.h; if (!free(x, y) || z.room[Math.floor(y) * z.w + Math.floor(x)]) continue; const n = z.solid[Math.floor(y) * z.w + Math.min(z.w - 1, Math.floor(x) + 1)] || z.solid[Math.min(z.h - 1, Math.floor(y) + 1) * z.w + Math.floor(x)]; if (!n && r() < 0.55) continue; g.fillStyle = leaf[Math.floor(r() * 3)]; g.globalAlpha = 0.75; g.beginPath(); g.ellipse(P(x), P(y), 2 + r() * 1.6, 1.2, r() * 3, 0, 6.283); g.fill(); }
  g.globalAlpha = 1;
  for (let i = 0; i < z.w * z.h * 0.02; i++) { const x = r() * z.w, y = r() * z.h; if (!free(x, y)) continue; g.save(); g.translate(P(x), P(y)); g.rotate(r() * 6.28); g.fillStyle = r() < 0.7 ? "rgba(214,204,182,.7)" : "rgba(150,170,170,.6)"; g.fillRect(-3, -4, 6, 8); g.restore(); }
  for (let i = 0; i < 16 + z.w * z.h * 0.003; i++) { const x = r() * z.w, y = r() * z.h; if (free(x, y)) blot(x, y, 0.4 + r() * 0.8, "rgba(70,22,20,.30)", 9); }
  // hazard floor paint
  for (const h of z.hazards) {
    if (h.k === "oil") { // a slick: one wobbly edge, a lighter rim, and a thin sheen of color
      const p0 = r() * 6.28, edge = (R: number) => { g.beginPath(); for (let i = 0; i <= 48; i++) { const q = (i / 48) * 6.283, d = R * (0.86 + 0.1 * Math.sin(q * 3 + p0) + 0.07 * Math.sin(q * 5 + p0 * 2.3) + 0.03 * Math.sin(q * 11 + p0)); g.lineTo(P(h.x + Math.cos(q) * d), P(h.y + Math.sin(q) * d)); } g.closePath(); };
      g.fillStyle = "rgba(14,14,20,.22)"; edge(2.62); g.fill(); g.fillStyle = "rgba(17,18,26,.74)"; edge(2.4); g.fill(); g.save(); edge(2.3); g.clip(); g.lineWidth = P(0.16);
      ["rgba(120,90,190,.20)", "rgba(70,140,170,.20)", "rgba(180,150,80,.16)"].forEach((c, k) => { g.strokeStyle = c; for (const [ox, oy, R] of [[-0.5, -0.4, 1.0], [0.9, 0.5, 0.65]]) { g.beginPath(); g.ellipse(P(h.x + ox), P(h.y + oy), P(R + k * 0.17), P((R + k * 0.17) * 0.6), p0, 0, 6.283); g.stroke(); } }); g.restore();
      for (let k = 0; k < 6; k++) { const q = r() * 6.28, d = 2.5 + r() * 0.7; g.fillStyle = "rgba(17,18,26,.6)"; g.beginPath(); g.ellipse(P(h.x + Math.cos(q) * d), P(h.y + Math.sin(q) * d), P(0.06 + r() * 0.13), P(0.05 + r() * 0.09), q, 0, 6.283); g.fill(); } }
    if (h.k === "crane") { g.save(); g.translate(P(h.x), P(h.y)); g.lineWidth = 7; g.strokeStyle = "rgba(226,178,52,.85)"; g.setLineDash([16, 12]); g.strokeRect(-P(3), -P(1.5), P(6), P(3)); g.setLineDash([]); g.strokeStyle = "rgba(226,178,52,.35)"; g.lineWidth = 5; g.beginPath(); g.moveTo(-P(3), -P(1.5)); g.lineTo(P(3), P(1.5)); g.moveTo(P(3), -P(1.5)); g.lineTo(-P(3), P(1.5)); g.stroke(); g.restore(); }
    if (h.k === "drum") { g.strokeStyle = "rgba(226,178,52,.35)"; g.lineWidth = 3; g.setLineDash([7, 7]); g.beginPath(); g.arc(P(h.x), P(h.y), P(0.75), 0, 6.283); g.stroke(); g.setLineDash([]); }
  }
  // the platform: a pale edge with a yellow warning line along the track, and the stop's name painted where you wait
  if (z.stops) for (const st of [z.stops.start, z.stops.exit]) if (st) { const up = st.ry < st.y ? -1 : 1, edge = st.ry - up * 1.5, L = P(6.4); g.save(); g.translate(P(st.x), P(edge)); g.fillStyle = "rgba(206,198,178,.82)"; g.fillRect(-L, up > 0 ? -P(0.42) : 0, L * 2, P(0.42)); g.fillStyle = "rgba(222,172,52,.85)"; g.fillRect(-L, up > 0 ? -P(0.78) : P(0.6), L * 2, P(0.18)); g.fillStyle = "rgba(20,24,24,.35)"; for (let x = -6; x <= 6; x++) g.fillRect(P(x) - 1, up > 0 ? -P(0.42) : 0, 2, P(0.42)); g.restore();
    g.save(); g.translate(P(st.x), P(st.y)); g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "rgba(236,226,198,.62)"; g.font = `700 ${P(1.05).toFixed(0)}px "Barlow Condensed", "Arial Narrow", sans-serif`; for (const sx of [-1, 1]) { g.save(); g.translate(P(4.7 * sx), 0); g.fillText("TRAM", 0, 0); g.restore(); } g.restore(); }
  // the tram stop
  { const e = z.exit; g.save(); g.translate(P(e.x), P(e.y)); g.fillStyle = "rgba(217,154,78,.16)"; g.beginPath(); g.arc(0, 0, P(3), 0, 6.283); g.fill(); g.strokeStyle = "rgba(217,154,78,.8)"; g.lineWidth = 6; g.setLineDash([20, 10]); g.beginPath(); g.arc(0, 0, P(3), 0, 6.283); g.stroke(); g.setLineDash([]); g.restore(); }
  return { canvas: cv, ppm };
}
