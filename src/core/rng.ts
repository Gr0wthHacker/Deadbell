/** Small seeded generator (sfc32). Same seed, same sequence, everywhere. */
export function hashStr(s: string): number {
  let h = 2166136261 >>> 0;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619) >>> 0;
  }
  h ^= h >>> 15; h = Math.imul(h, 2246822507) >>> 0; h ^= h >>> 13;
  return h >>> 0;
}
export class Rng {
  private a: number; private b: number; private c: number; private d: number;
  constructor(seed: number, label = "") {
    const h = label ? hashStr(label) : 0x9e3779b9;
    this.a = seed | 0; this.b = (seed ^ h) | 0; this.c = Math.imul(seed | 1, 0x85ebca6b) | 0; this.d = 1;
    for (let i = 0; i < 16; i++) this.u32();
  }
  /** where the sequence stands, for fingerprints */
  get mark(): number { return this.a; }
  u32(): number {
    const t = (((this.a + this.b) | 0) + this.d) | 0;
    this.d = (this.d + 1) | 0;
    this.a = this.b ^ (this.b >>> 9);
    this.b = (this.c + (this.c << 3)) | 0;
    this.c = (this.c << 21) | (this.c >>> 11);
    this.c = (this.c + t) | 0;
    return t >>> 0;
  }
  /** [0, 1) */
  f(): number { return this.u32() / 4294967296; }
  range(a: number, b: number): number { return a + (b - a) * this.f(); }
  /** whole number, both ends included */
  int(a: number, b: number): number { return a + Math.floor(this.f() * (b - a + 1)); }
  chance(p: number): boolean { return this.f() < p; }
  pick<T>(arr: readonly T[]): T { return arr[Math.floor(this.f() * arr.length)]; }
  shuffle<T>(arr: T[]): T[] {
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(this.f() * (i + 1));
      const t = arr[i]; arr[i] = arr[j]; arr[j] = t;
    }
    return arr;
  }
  weighted<T>(items: readonly T[], w: (t: T) => number): T {
    let tot = 0;
    for (const it of items) tot += Math.max(0, w(it));
    let r = this.f() * tot;
    for (const it of items) { r -= Math.max(0, w(it)); if (r < 0) return it; }
    return items[items.length - 1];
  }
}
