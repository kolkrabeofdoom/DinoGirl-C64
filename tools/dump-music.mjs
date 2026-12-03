// Holt die Stücke aus js/music.js des Browserspiels als JSON.
//   node tools/dump-music.mjs ../dino-girl/js/music.js > assets/music.json
import { readFileSync } from "node:fs";
import vm from "node:vm";
const src = readFileSync(process.argv[2], "utf8");
const a = src.indexOf("const Q");
const t = src.indexOf("const tracks");
const end = src.indexOf("\n  };", t);
const code = "(function(){" + src.slice(a, end + 5) + "\nreturn tracks;})()";
const tracks = vm.runInNewContext(code, {});
process.stdout.write(JSON.stringify(tracks));
