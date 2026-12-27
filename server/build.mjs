/** Packs the service into one file and writes it the way Vercel wants a finished build (.vercel/output, Build Output API v3).
 *  One file has no import paths left to get wrong, and one route answers every call however many parts its address has. */
import fs from "node:fs"; import path from "node:path"; import { build } from "esbuild";
const here = import.meta.dirname, out = path.join(here, ".vercel/output"), fn = path.join(out, "functions/api.func");
fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(fn, { recursive: true }); fs.mkdirSync(path.join(out, "static"), { recursive: true });
await build({ entryPoints: [path.join(here, "entry.ts")], outfile: path.join(fn, "index.mjs"), bundle: true, platform: "node", target: "node22", format: "esm", sourcemap: false, legalComments: "none", banner: { js: "import { createRequire as __cr } from 'node:module'; const require = __cr(import.meta.url);" } });
const put = (f, o) => fs.writeFileSync(f, JSON.stringify(o, null, 2) + "\n");
put(path.join(fn, "package.json"), { type: "module" });
put(path.join(fn, ".vc-config.json"), { runtime: "nodejs22.x", handler: "index.mjs", launcherType: "Nodejs", shouldAddHelpers: false, maxDuration: 60 });
put(path.join(out, "config.json"), { version: 3, routes: [{ src: "/api(/.*)?", dest: "/api" }, { src: "/.*", status: 404 }], crons: [{ path: "/api/cron/turn", schedule: "2 0 * * *" }] });
console.log(`Built ${path.relative(process.cwd(), fn)}, ${(fs.statSync(path.join(fn, "index.mjs")).size / 1024).toFixed(0)} KB`);
