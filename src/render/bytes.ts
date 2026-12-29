/** Model files. In a built page they come in parts, packed small and carried as text, so that home shows before the rest has come (tools/pack64.mjs makes them).
 *  Without parts, as on the dev server, the plain .bin is fetched whole. */
import { gunzip } from "./inflate";

export interface Span { v: number; nv: number; i: number; ni: number }
/** parts: the file of each and the models in it. bytes: how long the whole .bin is. planes: how many four byte fields each point has after its place */
export interface Index { meshes: Record<string, Span>; parts?: Record<string, { f: string; n: string[] }>; bytes?: number; planes?: number }

/** undoes squeeze() in tools/pack64.mjs for one model: each byte of a field had its own run, written as steps from the point before. Returns where the next model starts */
export function spread(m: Span, planes: number, from: Uint8Array, at: number, bin: ArrayBuffer): number {
  const n = m.nv, q = new Uint16Array(bin, m.v, n * 4), ix = new Uint16Array(bin, m.i, m.ni);
  for (let a = 0; a < 4; a++, at += n * 2) for (let i = 0, was = 0, o = a; i < n; i++, o += 4) { const z = from[at + i] | (from[at + n + i] << 8); q[o] = was = (was + ((z >>> 1) ^ -(z & 1))) & 65535; }
  for (let k = 0; k < planes; k++) { const t = new Uint8Array(bin, m.v + n * (8 + k * 4), n * 4); for (let a = 0; a < 4; a++, at += n) for (let i = 0, was = 0, o = a; i < n; i++, o += 4) t[o] = was = (was + from[at + i]) & 255; }
  for (let i = 0, was = 0, N = m.ni; i < N; i++) { const z = from[at + i] | (from[at + N + i] << 8); ix[i] = was = (was + ((z >>> 1) ^ -(z & 1))) & 65535; }
  return at + m.ni * 2;
}
function text64(s: string): Uint8Array<ArrayBuffer> { const f = (Uint8Array as unknown as { fromBase64?: (s: string) => Uint8Array<ArrayBuffer> }).fromBase64; if (f) return f(s); const t = atob(s), a = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) a[i] = t.charCodeAt(i); return a; }
async function open(b: Uint8Array<ArrayBuffer>): Promise<Uint8Array> { try { return new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()); } catch { /* not on this phone */ return gunzip(b); } }
/** a few models packed on their own, as one fused gun is: text in, the room they lie in out */
export async function packed(text: string, meshes: Record<string, Span>, planes: number, bytes: number): Promise<ArrayBuffer> { const b = await open(text64(text)), bin = new ArrayBuffer(bytes); let at = 0; for (const k in meshes) at = spread(meshes[k], planes, b, at, bin); return bin; }
const rest = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));

/** One model file and how much of it is here. The room for all of it is there from the start, so a model lies where the index says whichever part comes first */
export class Supply {
  readonly bin: ArrayBuffer; private part = new Map<string, string>(); private here = new Set<string>(); private asked = new Map<string, Promise<void>>(); private more: ((names: string[]) => void)[] = [];
  constructor(private json: Index, private dir: string) { this.bin = new ArrayBuffer(json.bytes!); for (const k in json.parts) for (const n of json.parts[k].n) this.part.set(n, k); }
  has(name: string): boolean { const p = this.part.get(name); return !!p && this.here.has(p); }
  /** the share of these that is here, 0 to 1 */
  share(names?: Iterable<string>): number { const L = this.list(names); return L.length ? L.filter((p) => this.here.has(p)).length / L.length : 1; }
  /** calls back each time a part has come, with the models in it */
  onMore(f: (names: string[]) => void) { this.more.push(f); }
  private list(names?: Iterable<string>): string[] { if (!names) return Object.keys(this.json.parts!); const L = new Set<string>(); for (const n of names) { const p = this.part.get(n); if (p) L.add(p); } return [...L]; }
  /** These models, or all of them. Settles once they are here, and fails after three tries at a part. Ask again to try again */
  need(names?: Iterable<string>): Promise<void> { return Promise.all(this.list(names).map((p) => this.get(p))).then(() => {}); }
  /** the same, one part after another, so whatever is asked for with need() goes first. Never fails: what did not come is asked for again when it is needed */
  async trickle(names?: Iterable<string>): Promise<void> { for (const p of this.list(names)) await this.get(p).catch(() => {}); }
  private get(p: string): Promise<void> { const hit = this.asked.get(p); if (hit) return hit; const q = this.fetch(p); this.asked.set(p, q); q.catch(() => this.asked.delete(p)); return q; }
  private async fetch(p: string): Promise<void> {
    const { f, n } = this.json.parts![p]; let b: Uint8Array | null = null;
    for (let i = 0; !b; i++) try { const r = await fetch(this.dir + f); if (!r.ok) throw new Error(`${f} did not load`); b = await open(text64(((await r.json()) as string[])[0])); } catch (e) { if (i > 1) throw e; await rest(400 + 1200 * i); }
    let at = 0, t = performance.now(); for (const k of n) { at = spread(this.json.meshes[k], this.json.planes ?? 5, b, at, this.bin); if (performance.now() - t > 6) { await rest(0); t = performance.now(); } } // a frame can be drawn in between
    this.here.add(p); for (const g of this.more) g(n);
  }
}
/** Opens `${base}.json` and what belongs to it. first: the models to wait for, all of them if not given */
export async function supply<J extends { meshes: Record<string, Span> }>(base: string, first?: Iterable<string>): Promise<{ json: J; bin: ArrayBuffer; supply?: Supply }> {
  const get = async (f: string) => { const r = await fetch(f); if (!r.ok) throw new Error(`${f}: ${r.status}`); return r; }, json = (await (await get(`${base}.json`)).json()) as J & Index;
  if (!json.parts) return { json, bin: await (await get(`${base}.bin`)).arrayBuffer() };
  const s = new Supply(json, base.slice(0, base.lastIndexOf("/") + 1)); await s.need(first); return { json, bin: s.bin, supply: s };
}
