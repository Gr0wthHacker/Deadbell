// A graphics card that draws nothing and writes down what it is asked for, so three.js runs its whole path on the CPU alone.
// n: draws, tris, shadow (tris of those into a target of its own), sent (bytes of buffers), pixels (bytes of pictures), compiled (programs), and what is held now: bufs, texs, targets
const LONE = { FLOAT: 0x1406, FLOAT_VEC2: 0x8b50, FLOAT_VEC3: 0x8b51, FLOAT_VEC4: 0x8b52, INT: 0x1404, BOOL: 0x8b56, FLOAT_MAT3: 0x8b5b, FLOAT_MAT4: 0x8b5c, SAMPLER_2D: 0x8b5e, SAMPLER_CUBE: 0x8b60, SAMPLER_2D_SHADOW: 0x8b62 };
const TYPE = { float: LONE.FLOAT, vec2: LONE.FLOAT_VEC2, vec3: LONE.FLOAT_VEC3, vec4: LONE.FLOAT_VEC4, int: LONE.INT, bool: LONE.BOOL, mat3: LONE.FLOAT_MAT3, mat4: LONE.FLOAT_MAT4, sampler2D: LONE.SAMPLER_2D, samplerCube: LONE.SAMPLER_CUBE, sampler2DShadow: LONE.SAMPLER_2D_SHADOW };
/** what is left of a shader once its #if lines are worked out */
function live(src) {
  const defs = new Map(), out = [], on = []; const all = () => on.every((q) => q.now);
  const test = (e) => { let s = e.replace(/\/\/.*|\/\*.*?\*\//g, "").replace(/defined\s*\(?\s*(\w+)\s*\)?/g, (_, k) => (defs.has(k) ? "1" : "0")); for (let i = 0; i < 4; i++) s = s.replace(/\b[A-Za-z_]\w*\b/g, (k) => defs.get(k) || "0"); try { return !!Function(`return (${s})`)(); } catch { return false; } };
  for (const l of src.split("\n")) {
    const m = /^\s*#\s*(\w+)\s*(.*)$/.exec(l); if (!m) { if (all()) out.push(l); continue; } const [, k, r] = m;
    if (k === "ifdef" || k === "ifndef" || k === "if") { const v = all() && (k === "if" ? test(r) : defs.has(r.trim().split(/\s/)[0]) === (k === "ifdef")); on.push({ now: v, done: v }); }
    else if (k === "elif") { const q = on.pop(), v = !q.done && all() && test(r); on.push({ now: v, done: q.done || v }); } else if (k === "else") { const q = on.pop(); on.push({ now: !q.done && all(), done: true }); } else if (k === "endif") on.pop();
    else if (k === "define" && all()) { const d = /^(\w+)(?!\()\s*(.*)$/.exec(r); if (d) defs.set(d[1], d[2].replace(/\/\/.*/, "").trim()); } else if (k === "undef" && all()) defs.delete(r.trim());
  }
  return out.join("\n").replace(/\/\*[\s\S]*?\*\/|\/\/.*/g, "");
}
/** uniforms and attributes that are named again after they are declared, as a real compiler keeps them */
function reads(vs, fs) {
  const U = new Map(), A = [], V = live(vs), F = live(fs);
  for (const s of [V, F]) {
    const types = new Map(); for (const m of s.matchAll(/struct\s+(\w+)\s*\{([^}]*)\}/g)) types.set(m[1], [...m[2].matchAll(/(\w+)\s+(\w+)\s*;/g)].map((q) => [q[1], q[2]]));
    for (const m of s.matchAll(/uniform\s+(?:(?:highp|mediump|lowp)\s+)?(\w+)\s+(\w+)\s*(?:\[\s*([^\]]+)\s*\])?\s*;/g)) { const [, t, n, k] = m; if ((s.match(new RegExp(`\\b${n}\\b`, "g")) ?? []).length < 2) continue; const c = k ? Number(Function(`return ${k.replace(/[A-Za-z_]\w*/g, (d) => (vs + "\n" + fs).match(new RegExp(`#define\\s+${d}\\s+(\\S+)`))?.[1] ?? d)}`)()) : 0; if (types.has(t)) for (let i = 0; i < (c || 1); i++) for (const [ft, f] of types.get(t)) U.set(`${n}${c ? `[${i}]` : ""}.${f}`, { type: TYPE[ft], size: 1 }); else U.set(c ? `${n}[0]` : n, { type: TYPE[t], size: c || 1 }); }
  }
  for (const m of V.matchAll(/(?:^|[;{}\n])\s*(?:attribute|in)\s+(\w+)\s+(\w+)\s*;/g)) if ((V.match(new RegExp(`\\b${m[2]}\\b`, "g")) ?? []).length > 1) A.push({ name: m[2], type: TYPE[m[1]], size: 1 });
  return { U: [...U].map(([name, q]) => ({ name, ...q })), A };
}
const BYTES = { 0x8058: 4, 0x8c43: 4, 0x881a: 8, 0x8814: 16, 0x81a6: 4, 0x81a5: 2, 0x8cac: 4, 0x88f0: 4 };
export function fakeGL(width, height) {
  const n = { draws: 0, tris: 0, shadow: 0, sent: 0, sends: 0, pixels: 0, compiled: 0, uniforms: 0, bufs: 0, texs: 0, targets: 0 }, cv = { width, height, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => gl };
  let fb = null, bound = {}, tex = null, rb = null; const K = { VERSION: 0x1f02, SHADING_LANGUAGE_VERSION: 0x8b8c, MAX_TEXTURE_IMAGE_UNITS: 0x8872, SCISSOR_BOX: 0xc10, VIEWPORT: 0xba2, RENDERER: 0x1f01, VENDOR: 0x1f00 };
  const size = (d) => (typeof d === "number" ? d : d.byteLength), held = (o, b, k) => { n[k] += b - (o.b ?? 0); o.b = b; };
  const draw = (c, k) => { n.draws++; const t = (c / 3) * k; n.tris += t; if (fb) n.shadow += t; };
  const own = {
    canvas: cv, drawingBufferWidth: width, drawingBufferHeight: height, n, getContextAttributes: () => ({ alpha: true, antialias: true }), getExtension: (k) => (/lose|debug/.test(k) ? null : {}), getSupportedExtensions: () => [],
    getParameter: (p) => (p === K.VERSION ? "WebGL 2.0" : p === K.SHADING_LANGUAGE_VERSION ? "WebGL GLSL ES 3.00" : p === K.SCISSOR_BOX || p === K.VIEWPORT ? new Int32Array([0, 0, width, height]) : p === K.RENDERER || p === K.VENDOR ? "none" : p === 0x0d33 ? 8192 : p === K.MAX_TEXTURE_IMAGE_UNITS ? 16 : p === 0x8d57 ? 4 : 1024),
    getShaderPrecisionFormat: () => ({ precision: 23, rangeMin: 127, rangeMax: 127 }), createShader: (t) => ({ t }), shaderSource: (s, q) => { s.src = q; }, compileShader() {}, getShaderParameter: () => true, getShaderInfoLog: () => "", createProgram: () => ({ s: [] }), attachShader: (p, s) => p.s.push(s),
    linkProgram: (p) => { n.compiled++; const v = p.s.find((s) => s.t === 0x8b31), f = p.s.find((s) => s.t === 0x8b30); Object.assign(p, reads(v.src, f.src)); }, getProgramInfoLog: () => "", getProgramParameter: (p, k) => (k === 0x8b86 ? p.U.length : k === 0x8b89 ? p.A.length : true), getActiveUniform: (p, i) => p.U[i], getActiveAttrib: (p, i) => p.A[i], getUniformLocation: (p, k) => ({ k }), getAttribLocation: (p, k) => p.A.findIndex((a) => a.name === k), getUniformBlockIndex: () => -1,
    createBuffer: () => ({}), deleteBuffer: (b) => held(b, 0, "bufs"), bindBuffer: (t, b) => { bound[t] = b; }, bufferData: (t, d) => { const b = size(d); n.sent += b; n.sends++; if (bound[t]) held(bound[t], b, "bufs"); }, bufferSubData: (t, o, d, s, k) => { n.sent += k ? k * d.BYTES_PER_ELEMENT : d.byteLength; n.sends++; },
    createTexture: () => ({}), deleteTexture: (t) => held(t, 0, "texs"), bindTexture: (t, q) => { tex = q; }, texStorage2D: (t, l, f, w, h) => { let b = 0; for (let i = 0; i < l; i++) b += Math.max(1, w >> i) * Math.max(1, h >> i) * (BYTES[f] ?? 4); if (tex) held(tex, b, "texs"); }, texImage2D: (...a) => { if (tex && a.length > 6 && !a[1] && a[3] > 1) held(tex, a[3] * a[4] * (BYTES[a[2]] ?? 4), "texs"); }, texSubImage2D: (...a) => { n.pixels += a.length > 7 ? a[4] * a[5] * 4 : 0; },
    createRenderbuffer: () => ({}), bindRenderbuffer: (t, b) => { rb = b; }, renderbufferStorage: (t, f, w, h) => rb && held(rb, w * h * (BYTES[f] ?? 4), "targets"), renderbufferStorageMultisample: (t, s, f, w, h) => rb && held(rb, s * w * h * (BYTES[f] ?? 4), "targets"), deleteRenderbuffer: (b) => held(b, 0, "targets"),
    createFramebuffer: () => ({}), bindFramebuffer: (t, b) => { fb = b; }, checkFramebufferStatus: () => 0x8cd5, createVertexArray: () => ({}), createSampler: () => ({}), getError: () => 0, isContextLost: () => false, fenceSync: () => ({}), clientWaitSync: () => 0x911a, readPixels() {},
    drawElements: (m, c) => draw(c, 1), drawArrays: (m, f, c) => draw(c, 1), drawElementsInstanced: (m, c, t, o, k) => draw(c, k), drawArraysInstanced: (m, f, c, k) => draw(c, k),
  };
  for (const k of ["1f", "2f", "3f", "4f", "1i", "1iv", "1fv", "2fv", "3fv", "4fv"]) own["uniform" + k] = () => { n.uniforms++; }; for (const k of ["3fv", "4fv"]) own["uniformMatrix" + k] = () => { n.uniforms++; };
  const NAMES = { VERTEX_SHADER: 0x8b31, FRAGMENT_SHADER: 0x8b30, LINK_STATUS: 0x8b82, ACTIVE_UNIFORMS: 0x8b86, ACTIVE_ATTRIBUTES: 0x8b89, FRAMEBUFFER_COMPLETE: 0x8cd5, FLOAT: 0x1406, UNSIGNED_BYTE: 0x1401, UNSIGNED_SHORT: 0x1403, UNSIGNED_INT: 0x1405, BYTE: 0x1400, SHORT: 0x1402, INT: 0x1404, HALF_FLOAT: 0x140b, TRIANGLES: 4, LINES: 1, RGBA8: 0x8058, SRGB8_ALPHA8: 0x8c43, RGBA16F: 0x881a, RGBA32F: 0x8814, DEPTH_COMPONENT24: 0x81a6, DEPTH_COMPONENT16: 0x81a5, DEPTH_COMPONENT32F: 0x8cac, DEPTH24_STENCIL8: 0x88f0, RGBA: 0x1908, MAX_TEXTURE_SIZE: 0x0d33, MAX_SAMPLES: 0x8d57, ARRAY_BUFFER: 0x8892, ELEMENT_ARRAY_BUFFER: 0x8893, TEXTURE0: 0x84c0, TEXTURE_2D: 0xde1, CULL_FACE: 0xb44, DEPTH_TEST: 0xb71, BLEND: 0xbe2, SCISSOR_TEST: 0xc11, STENCIL_TEST: 0xb90, POLYGON_OFFSET_FILL: 0x8037, FRAMEBUFFER: 0x8d40, DRAW_FRAMEBUFFER: 0x8ca9, READ_FRAMEBUFFER: 0x8ca8, RENDERBUFFER: 0x8d41, BACK: 0x405, NONE: 0, INVALID_INDEX: 0xffffffff, ...K };
  let made = 0x20000; const nil = () => {}; const gl = own; // every other name is a constant of its own, or a call that does nothing
  const wide = new Proxy(own, { get(t, k) { if (k in t) return t[k]; if (typeof k !== "string") return undefined; return (t[k] = /^[A-Z0-9_]+$/.test(k) ? NAMES[k] ?? made++ : nil); } }); cv.getContext = () => wide; return { gl: wide, canvas: cv, n };
}
