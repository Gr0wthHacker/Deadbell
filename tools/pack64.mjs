// Turns the two model files into text, so every place the page is opened from can load them.
import fs from "node:fs";
for (const n of ["kit", "people"]) { fs.writeFileSync(`dist/assets/${n}.b64.json`, JSON.stringify([fs.readFileSync(`public/assets/${n}.bin`).toString("base64")])); fs.rmSync(`dist/assets/${n}.bin`, { force: true }); }
