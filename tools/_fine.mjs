// The cast with the fine meshes of the Ringers in place of the light ones, for tools that take close pictures.
import fs from "node:fs"; import path from "node:path";
export function finePeople(root) {
  const A = path.join(root, "public/assets"), json = JSON.parse(fs.readFileSync(path.join(A, "people.json"))), parts = [fs.readFileSync(path.join(A, "people.bin"))]; let at = parts[0].length;
  for (const f of fs.readdirSync(path.join(A, "hd")).filter((n) => /^[a-z]+\.json$/.test(n))) {
    const n = f.slice(0, -5), m = JSON.parse(fs.readFileSync(path.join(A, "hd", f))).meshes[n], b = fs.readFileSync(path.join(A, "hd", n + ".bin")), gap = (4 - (at % 4)) % 4; parts.push(Buffer.alloc(gap), b); at += gap;
    json.meshes[n] = { ...m, v: m.v + at, i: m.i + at }; at += b.length;
  }
  const b = Buffer.concat(parts); return { json, bin: b.buffer.slice(b.byteOffset, b.byteOffset + b.length) };
}
