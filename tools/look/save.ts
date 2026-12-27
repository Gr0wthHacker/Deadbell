/** Writes a save of a player some weeks in, for looking at screens. npx vite-node tools/look/save.ts OUT.json [days] */
import fs from "node:fs"; import { simulate } from "../power_sim";
const a = process.argv.slice(2).filter((x) => !x.endsWith(".ts")), s = simulate("regular", 45, 0, 18, Number(a[1] ?? 14), 3).save; s.name = "Copper Finch 27"; s.scrap += 900; s.created = Date.now(); fs.writeFileSync(a[0], JSON.stringify(s));
