// Walks the menus of the built game over the real 3D set and saves pictures. node tools/run_menus.mjs OUT WxH [save.json] screens... then over.py
import fs from "node:fs";
let s = fs.readFileSync(new URL("./run_app.mjs", import.meta.url), "utf8"); const cut = s.indexOf('press(btn("Ride line 1"))'), imp = s.indexOf("const js = fs.readdirSync");
const wh = process.argv[3] ?? "390x844", save = process.argv[4], list = process.argv.slice(5);
s = s.slice(0, imp).replace('process.argv[4] ?? "390x844"', JSON.stringify(wh)) + (save && save !== "-" ? `w.localStorage.setItem("deadbell.save", fs.readFileSync(${JSON.stringify(save)}, "utf8"));` : "") + s.slice(imp, cut) + `
for (const id of ${JSON.stringify(list)}) { const [a, t] = id.split(":"); if (t !== undefined && a === "press") { press(btn(t)); } else { w.app.go(a, t && /^\\d+$/.test(t) ? Number(t) : t); } await sleep(40); await step(14); await sleep(60); await step(14); await step(30); shot(id.replace(/[: ]/g, "_")); console.log(id, $("#ui")?.className, $("#ui h1")?.textContent); }
console.log("errors", errors, "gl", px.getError()); process.exit(errors ? 1 : 0);`;
s = s.replaceAll("import.meta.url", JSON.stringify(import.meta.url)); const f = new URL("../node_modules/.cache/run_menus.mjs", import.meta.url); fs.mkdirSync(new URL("../node_modules/.cache", import.meta.url), { recursive: true }); const g = new URL(f.href.replace(".mjs", `_${process.pid}.mjs`)); fs.writeFileSync(g, s); await import(g); 
