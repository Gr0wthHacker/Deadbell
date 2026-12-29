import { describe, expect, it, beforeAll, afterAll, vi } from "vitest"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
// @ts-expect-error a tool without types
import { packPics } from "../tools/pack64.mjs";
/* The menu pictures of a packed build: a few dozen to a file, a list in the page, and every one of them still found. */
const dir = fs.mkdtempSync(path.join(os.tmpdir(), "pics-")), at = path.join(dir, "assets"), names = fs.readdirSync("public/assets/pic").filter((f) => f.endsWith(".webp")).map((f) => f.slice(0, -5)); let list: Record<string, string[]> = {};
beforeAll(() => { fs.mkdirSync(at, { recursive: true }); fs.cpSync("public/assets/pic", path.join(at, "pic"), { recursive: true }); fs.writeFileSync(path.join(dir, "index.html"), "<html><body>\n<p></p></body></html>"); packPics(at); list = JSON.parse(/<script id="pics" type="application\/json">(.*?)<\/script>/.exec(fs.readFileSync(path.join(dir, "index.html"), "utf8"))![1]); });
afterAll(() => fs.rmSync(dir, { recursive: true, force: true }));
describe("pictures in bundles", () => {
  it("keeps every picture, byte for byte, in a file or in one bundle", () => {
    const where = new Map(Object.entries(list).flatMap(([f, ns]) => ns.map((n) => [n, f] as const))); expect(where.size).toBe(Object.values(list).flat().length);
    for (const n of names) { const f = where.get(n), was = fs.readFileSync(`public/assets/pic/${n}.webp`); if (f) { expect(fs.existsSync(path.join(at, "pic", `${n}.webp`)), n).toBe(false); expect(Buffer.from(JSON.parse(fs.readFileSync(path.join(at, "pic", f), "utf8"))[n], "base64").equals(was), n).toBe(true); } else expect(fs.existsSync(path.join(at, "pic", `${n}.webp`)), n).toBe(true); }
  });
  it("leaves few files and none of them heavy", () => { expect(fs.readdirSync(path.join(at, "pic")).length).toBeLessThan(110); for (const f of Object.keys(list)) expect(fs.statSync(path.join(at, "pic", f)).size, f).toBeLessThan(360 * 1024); });
  it("a picture is drawn from its bundle, the bundle is fetched once, and one that cannot be had is hidden", async () => {
    const [f, ns] = Object.entries(list).find(([k]) => k.startsWith("find"))!, tag = { textContent: JSON.stringify(list) }; let asked = 0; const made: Record<string, unknown>[] = [];
    vi.stubGlobal("document", { getElementById: (id: string) => (id === "pics" ? tag : null), createElement: () => { const i = { dataset: {}, style: {}, src: "" }; made.push(i); return i; } }); let ok = true;
    vi.stubGlobal("fetch", async (u: string) => { asked++; return ok ? { ok: true, json: async () => JSON.parse(fs.readFileSync(path.join(dir, u), "utf8")) } : { ok: false }; }); vi.resetModules(); const { pic } = await import("../src/ui/pics"), wait = () => new Promise((r) => setTimeout(r, 20));
    const a = pic(ns[0]), b = pic(ns[1]); await wait(); expect(asked).toBe(1); expect(a.src).toMatch(/^data:image\/webp;base64,/); expect(b.src).not.toBe(a.src); expect(pic(ns[0]).src, `${f} is here`).toBe(a.src); expect(pic("power").src).toBe("assets/pic/power.webp");
    ok = false; const c = pic(list[Object.keys(list).find((k) => k.startsWith("foe"))!][0]); await wait(); expect(c.style.visibility).toBe("hidden"); ok = true; const d = pic(c.dataset.pic!); await wait(); expect(d.src, "asked for again").toMatch(/^data:/); vi.unstubAllGlobals();
  });
});
