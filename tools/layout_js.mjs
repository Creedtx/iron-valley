// plans/act4_layout.json (the approved maps) -> game/act4_layout.js (what the game is built from). Run it after a change of the plan.
//   node tools/layout_js.mjs
import { readFileSync, writeFileSync } from 'node:fs';
const root = new URL('..', import.meta.url), L = JSON.parse(readFileSync(new URL('plans/act4_layout.json', root)));
delete L.note;
for (const s of Object.values(L.sites)) for (const k of Object.keys(s)) if (Array.isArray(s[k]) && !s[k].length) delete s[k];
const js = `// made by tools/layout_js.mjs from plans/act4_layout.json (approved by the owner on 22 Dec 2026): do not edit by hand.\n// Metres, the game's own coordinates: x east, z south; box = [x0, z0, x1, z1]; lv = the level a thing arrives, until = the level it goes.\nexport default ${JSON.stringify(L).replace(/"([a-zA-Z_]\w*)":/g, '$1:')};\n`;
writeFileSync(new URL('game/act4_layout.js', root), js); console.log(`game/act4_layout.js ${(js.length / 1024).toFixed(1)} KB`);
