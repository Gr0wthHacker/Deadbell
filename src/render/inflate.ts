/** Opens gzip for browsers that have no DecompressionStream (iPhones before iOS 16.4). About ten times slower, and used by nobody else. */
const EXTRA_L = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0], BASE_L = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258];
const EXTRA_D = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13], BASE_D = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577];
const ORDER = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
/** how many codes there are of each length, and the symbols in code order */
interface Tree { n: Uint16Array; s: Uint16Array }
function tree(len: ArrayLike<number>, from: number, to: number): Tree { const n = new Uint16Array(16), at = new Uint16Array(16), s = new Uint16Array(to - from); for (let i = from; i < to; i++) n[len[i]]++; n[0] = 0; for (let i = 1; i < 16; i++) at[i] = at[i - 1] + n[i - 1]; for (let i = from; i < to; i++) if (len[i]) s[at[len[i]]++] = i - from; return { n, s }; }
export function gunzip(b: Uint8Array): Uint8Array {
  let p = 10; const flags = b[3]; if (flags & 4) p += 2 + b[p] + b[p + 1] * 256; if (flags & 8) while (b[p++]); if (flags & 16) while (b[p++]); if (flags & 2) p += 2;
  const L = b.length, out = new Uint8Array(b[L - 4] + b[L - 3] * 256 + b[L - 2] * 65536 + b[L - 1] * 16777216); let o = 0, bit = 0, have = 0;
  const bits = (n: number) => { while (have < n) { if (p >= L) throw new Error("cut short"); bit |= b[p++] << have; have += 8; } const v = bit & ((1 << n) - 1); bit >>>= n; have -= n; return v; };
  const code = (t: Tree) => { let c = 0, first = 0, at = 0; for (let l = 1; l < 16; l++) { c |= bits(1); const n = t.n[l]; if (c - n < first) return t.s[at + c - first]; at += n; first = (first + n) << 1; c <<= 1; } throw new Error("bad code"); };
  for (let last = 0; !last; ) {
    last = bits(1); const kind = bits(2);
    if (!kind) { bit = have = 0; const n = b[p] + b[p + 1] * 256; p += 4; out.set(b.subarray(p, p + n), o); p += n; o += n; continue; }
    const len = new Uint8Array(320); let lit: Tree, dist: Tree;
    if (kind === 1) { len.fill(8, 0, 144).fill(9, 144, 256).fill(7, 256, 280).fill(8, 280, 288); lit = tree(len, 0, 288); len.fill(5, 0, 30); dist = tree(len, 0, 30); }
    else { const nl = bits(5) + 257, nd = bits(5) + 1, nc = bits(4) + 4, cl = new Uint8Array(19); for (let i = 0; i < nc; i++) cl[ORDER[i]] = bits(3); const t = tree(cl, 0, 19); for (let i = 0; i < nl + nd; ) { const v = code(t); if (v < 16) { len[i++] = v; continue; } const w = v === 16 ? len[i - 1] : 0; for (let k = v === 16 ? 3 + bits(2) : v === 17 ? 3 + bits(3) : 11 + bits(7); k > 0; k--) len[i++] = w; } lit = tree(len, 0, nl); dist = tree(len, nl, nl + nd); }
    for (;;) { const v = code(lit); if (v < 256) { out[o++] = v; continue; } if (v === 256) break; const n = BASE_L[v - 257] + bits(EXTRA_L[v - 257]), q = code(dist), d = BASE_D[q] + bits(EXTRA_D[q]); for (let i = 0; i < n; i++, o++) out[o] = out[o - d]; }
  }
  return out;
}
