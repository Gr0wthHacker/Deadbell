import { zoneCfg } from "./balance";
import { Sim } from "../src/core/sim";
import { HumanBot, HUMANS } from "../src/core/bot";
const [line, st, i] = JSON.parse(process.env.A!) as any; const c = zoneCfg({ kind: "zones", style: st, line, ratio: 1, i }), s = new Sim(c), b = new HumanBot((HUMANS as any)[st], i + 1); const hist: string[] = [];
let lastKey = "", keyT = 0, end = "";
while (!s.over && s.t < 500) { const q = b.input(s); s.step(q); for (const e of s.ev) if (!["step","hit","kill","fire","wall","pickup","notice","strike","wind","dodge","hurt","swap","reload","arc","bounce"].includes(e.t)) { hist.push(`${s.t.toFixed(1)} ${e.t} ${e.k ?? ""} ${e.x?.toFixed(0)},${e.y?.toFixed(0)}`); if (hist.length > 14) hist.shift(); }
 const k = (b as any).key; if (k !== lastKey) { lastKey = k; keyT = s.t; }
 const e = s.zone.exit; let ok = false; for (let y = -1; y < 2; y++) for (let x = -1; x < 2; x++) if (s.playerField[s.cell(e.x + x, e.y + y)] < 65535) ok = true;
 if (!ok || s.t - keyT > 60) { let n = 0; for (const v of s.playerField) if (v < 65535) n++; const p = s.picks.find((q) => "p" + q.id === k); end = ["RES", line, st, i, ok ? "same goal" : "cut off", s.t.toFixed(1), "reach", n, "me", s.x.toFixed(1), s.y.toFixed(1), k, JSON.stringify(p), hist.join(" | ")].join(" ") + "\n";
  for (let y = -7; y <= 7; y++) { let r = "RES "; for (let x = -14; x <= 14; x++) { const X = Math.floor(s.x) + x, Y = Math.floor(s.y) + y; r += x === 0 && y === 0 ? "@" : p && Math.floor(p.x) === X && Math.floor(p.y) === Y ? "P" : ".#o3"[s.sol(X, Y)] ?? "?"; } end += r + "\n"; } end += JSON.stringify(s.zone.sealed); break; } }
console.log(end || `RES fine ${line} ${st} ${i} ${s.over} ${s.t}`);
