# Level 1: traceability from bible to build

Every Level 1 requirement in the Game Design Bible v2.1, where it is implemented, and how it is
verified. Test names refer to `tests/level1.test.js` (unit) and `tools/e2e_level1.mjs` (browser).

| Bible | Requirement | Implementation | Verified by |
|---|---|---|---|
| Ch. 8, data/trees.json | Poplar: $10 seedling, 3 min growth, 4 bundles, stages at 0/20/55/100% | `sim/sim.js` step(), `sim/world.js` stageOf() | unit: planting/maturity timing, stage thresholds |
| Ch. 8 | Season factor (spring x1.10), watering +25% for the stage | `sim/sim.js`, `sim/world.js` seasonOf() | unit: maturity timing; watering speeds the stage |
| Ch. 8 | Trees never die; stump clears in 20 s | `sim/sim.js` (no decay code; stump timer) | unit tests; bot playthrough |
| Ch. 8 | Hand harvest 8 s (v2.1) | `data/economy.json` harvest_seconds.hand_tool | bot playthrough vs model |
| Ch. 10 | Hand trolley: capacity 5, $40 | `data/vehicles.json`, carryCapacity() | unit: one trip with trolley, two by hand |
| Ch. 14 | Starting cash $250; poplar logs $0.06/kg, 100 kg bundles (orderPayout formula) | `newGame()`, `unitPrice()` uses `src/sim/model.mjs` | unit: starting values, 400 kg sale pays $24 |
| Ch. 14 | Purchases are not running costs; seedlings are | `lvl.spend` vs capex in `command()` | unit: purchases leave net at 0 |
| Ch. 16 | 6 milestones, final target $450 net | `data/levels.json` objectives, `checkObjectives()` | unit: bot completes; e2e: level completed in page |
| Ch. 16 | Design window 18-22 min | balance model + bot | unit: bot within window and within 25% of the model |
| Ch. 17 | FTUE: intro, plant, plant row, water, old tree, stack, Bilal, card, trolley | `ui/ftue.js` | e2e: mentor shown, ftue_step telemetry |
| Ch. 7 | Camera 50° pitch, 45° yaw, FOV 30°, pan bounds, pinch/wheel zoom | `render/scene.js` | e2e screenshots (desktop, phone) |
| Ch. 7 | Touch, mouse and keyboard controls | `main.js` bindInput() | e2e: click on a plot plants it |
| Ch. 26 | HUD: cash and $/min, level bar, objective card with "show me", bottom actions, toasts | `ui/hud.js`, `index.html` | e2e screenshots |
| Ch. 26 | Confirm only irreversible actions | reset needs two taps; no other confirms | manual |
| Ch. 27 | 44 px targets, text scale 100-150%, reduced motion, high contrast, no colour-only info | `index.html` CSS, `applyPrefs()` | e2e: tap targets, text-size preference |
| Ch. 28 | English only (v2.2), all text in one string table | `i18n/strings.js` | e2e: English even when the platform reports ur-PK |
| Ch. 9, 14 (v2.2) | US dollars; logs sold by weight ($/kg x bundle kg), Bilal's scale | `pricePerKg()`, sell command, `data/trees.json` | unit: 400 kg -> $24; e2e: sale event kg x $0.06 |
| Ch. 23 (v2.2-2.3) | Blender-generated models: real-world size, triangles, materials, UVs, baked AO, clips and nodes per `data/art/asset_specs.json`; bundle weight matches data | `blender/build.py`, `blender/welib/qa.py` | asset build exit code (0 issues), reports/assets.md |
| Ch. 32 (v2.2) | Render budget <= 150K triangles, <= 120 draw calls; quality tiers | `render/scene.js` QUALITY, instancing | e2e: measured at medium and low |
| Ch. 25 | Audio after first gesture, follows platform mute | `audio/sfx.js` | e2e: mute and unmute |
| Ch. 29 | Deterministic 10 Hz simulation separate from rendering | `sim/*` (no DOM imports) | unit: command replay gives identical state |
| Ch. 30 | SDK first; firstFrameReady, then loadData, then gameReady once loading is gone | `main.js` boot(), `platform/platform.js` | e2e: lifecycle on source and bundle |
| Ch. 30 | onPause stops loop and saves; onResume restarts | `pause()` / `resume()` | e2e |
| Ch. 30 | No outside network calls; bundle rules | vendored three.js; `tools/package.mjs` | e2e: request interception; package check |
| Ch. 31 | Versioned save, CRC32, two slots, migrations, < 64 KiB, autosave triggers | `sim/save.js`, `save()` in main.js | unit: round trip, corrupt-slot fallback, migrations; e2e: 4 KiB save, reload |
| Ch. 34 | Telemetry: session, ftue_step, level, milestone, purchase, sale, stall, perf, save_error | `platform/telemetry.js`, `main.js` | e2e: events present |
| Ch. 18 | Model calibrated from the real simulation | `owner.overhead_s_per_tree` used by `src/sim/model.mjs` | unit: sim and model agree within 25% |

## Results at the time of writing

- `npm run check`: data valid, 16/16 levels pass the balance model, 14/14 unit tests pass.
- `node tools/e2e_level1.mjs`: 53/53 browser checks pass.
- Bot playthrough: an attentive bot finishes Level 1 in 16-17.5 minutes (model optimiser 16.1,
  reference 20.1, casual 27.8).
