/** Loads a model file. Built pages carry them as text, the dev server as plain bytes. */
export async function bytes(base: string): Promise<ArrayBuffer> {
  if (import.meta.env?.PROD) { const r = await fetch(`${base}.b64.json`); if (!r.ok) throw new Error(`${base} did not load`); const s = atob(((await r.json()) as string[])[0]), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return a.buffer; }
  const r = await fetch(`${base}.bin`); if (!r.ok) throw new Error(`${base} did not load`); return r.arrayBuffer();
}
