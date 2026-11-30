// Builds the YouTube Playables bundle (bible Ch. 30):
//   dist/playables/index.html  - SDK script first, then the game
//   dist/playables/game.js     - all game code + three.js, one minified ES module
//   dist/woodland-empire-playables.zip
// Then checks the bundle rules: no outside URLs in code, file sizes, total size.
import { build } from 'esbuild';
import { readFile, writeFile, mkdir, rm, stat, cp, readdir } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const out = join(root, 'dist', 'playables');
await rm(out, { recursive: true, force: true });
await mkdir(out, { recursive: true });

await build({
  entryPoints: [join(root, 'game', 'src', 'main.js')],
  bundle: true, format: 'esm', minify: true, target: 'es2020',
  outfile: join(out, 'game.js'), legalComments: 'eof', logLevel: 'warning',
  splitting: false,
});
await cp(join(root, 'game', 'assets'), join(out, 'assets'), { recursive: true });
let html = await readFile(join(root, 'game', 'index.html'), 'utf8');
html = html.replace(/<script type="importmap">[\s\S]*?<\/script>\n?/, '');
html = html.replace(/<!-- Playables build:[^>]*-->/, '<script src="https://www.youtube.com/game_api/v1"></script>');
html = html.replace('<script type="module" src="./src/main.js"></script>', '<script type="module" src="./game.js"></script>');
await writeFile(join(out, 'index.html'), html);

const SDK = 'https://www.youtube.com/game_api/v1';
const issues = [];
const js = await readFile(join(out, 'game.js'), 'utf8');
const urls = [...js.matchAll(/https?:\/\/[a-z0-9.-]+\.[a-z]{2,}[^\s"'`)]*/gi)].map((m) => m[0])
  .filter((u) => !/^https?:\/\/(www\.)?w3\.org\//.test(u) && !u.startsWith('https://github.com/mrdoob') && !u.startsWith('https://threejs.org'));
if (urls.length) issues.push(`outside URLs in game.js: ${[...new Set(urls)].slice(0, 5).join(', ')}`);
if (!html.includes(SDK) || html.indexOf(SDK) > html.indexOf('game.js')) issues.push('SDK script must come before the game script');
const sizes = {};
for (const f of ['index.html', 'game.js']) sizes[f] = (await stat(join(out, f))).size;
for (const dir of ['assets/models', 'assets/textures']) for (const f of await readdir(join(out, dir))) sizes[`${dir}/${f}`] = (await stat(join(out, dir, f))).size;
const total = Object.values(sizes).reduce((a, b) => a + b, 0);
try { execFileSync('zip', ['-qrX', join(root, 'dist', 'woodland-empire-playables.zip'), '.'], { cwd: out }); } catch (e) { issues.push(`zip failed: ${e.message}`); }
for (const [f, n] of Object.entries(sizes)) console.log(`${f.padEnd(30)} ${(n / 1024).toFixed(0).padStart(6)} KiB${n > 512 * 1024 ? '  (SHOULD: above the 512 KiB per-file recommendation)' : ''}`);
console.log(`${'total'.padEnd(30)} ${(total / 1024).toFixed(0).padStart(6)} KiB  (MUST stay far below 30 MiB)`);
if (total > 30 * 1024 * 1024) issues.push('bundle above 30 MiB');
for (const i of issues) console.log(`FAIL  ${i}`);
console.log(issues.length ? 'bundle check FAILED' : 'bundle check passed');
process.exit(issues.length ? 1 : 0);
