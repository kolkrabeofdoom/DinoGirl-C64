// Liest js/levels.js aus dem Browserspiel und gibt die Kapitel als JSON aus.
//   node tools/dump-levels.mjs ../dino-girl/js/levels.js > assets/levels.json
import { readFileSync } from "node:fs";
import vm from "node:vm";
const src = readFileSync(process.argv[2], "utf8");
const ctx = { window: {} };
vm.createContext(ctx);
vm.runInContext(src, ctx);
process.stdout.write(JSON.stringify(ctx.window.DINO_LEVELS, null, 1));
