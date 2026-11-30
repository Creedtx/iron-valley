# Woodland Empire: Level 1 build

Level 1 of the game is playable, as specified in the Game Design Bible v2.1:
*The First Woodlot*. Plant poplars, water them, cut grandmother's old tree, stack the logs,
sell them to Bilal at the gate, buy the hand trolley and a second row of plots, and earn
$450 of net profit. Money is in US dollars and logs sell by weight ($0.06 per kg for poplar).

## Run it

Serve the `woodland-empire/` folder (not `game/`, because the game imports the shared
formulas from `../src/sim`), then open `/game/`:

```bash
cd woodland-empire
npm run serve                     # python3 tools/serve.py 8090
# open http://localhost:8090/game/            (add ?debug for telemetry in the console)
```

### On an Android phone (Termux)

Woodland Empire gets its own folder, `~/woodland-empire`, separate from any Iron Valley copy.
Only the `woodland-empire/` part of the repository is downloaded (about 3 MB).

One time:

```bash
pkg update && pkg install -y python git
git clone --filter=blob:none --sparse -b ccr-3feaa1fc-tc44q0 https://github.com/Creedtx/iron-valley.git ~/woodland-empire
cd ~/woodland-empire && git sparse-checkout set woodland-empire
echo "alias we='bash ~/woodland-empire/woodland-empire/tools/termux.sh'" >> ~/.bashrc && source ~/.bashrc
```

Every time after that, type `we`. It pulls the latest version and starts the server. Then open
Chrome on the same phone at **http://localhost:8090/game/**. Ctrl+C stops the server. The save
lives in Chrome and survives updates.

## Controls

| Action | Touch / mouse | Keyboard |
|---|---|---|
| Plant / water / harvest | Tap the plot or tree (the job is added to the owner's queue) | Tab to a target, Enter |
| Plant a whole row | **Plant row** button | Button |
| Sell logs | Tap Bilal, the log pile or **Sell logs** | 2 |
| Shop | **Shop** button or the seedling crate | 1 |
| Walk | Tap the ground | Arrows / WASD |
| Pan / zoom | Drag, two-finger drag, pinch, mouse wheel | + / - |
| Close a panel | ✕ or tap outside | Esc |

## Architecture (bible Ch. 29)

```
game/
  index.html             loading screen, HUD styles (high contrast, text scale, RTL)
  vendor/three.module.min.js   three.js r170 (MIT, see three.LICENSE) + addons (GLTFLoader, Sky, SkeletonUtils)
  assets/                built GLB models and textures (from blender/)
  src/
    main.js              boot order, fixed-step loop, input, save cadence, glue
    generated/defs.js    data/*.json as a module (npm run defs) - never edit by hand
    sim/                 pure deterministic simulation, also run by the Node tests
      world.js           indexed data + map, stages, seasons
      sim.js             state, commands, 10 Hz step, owner job queue, objectives
      save.js            versioned save, CRC32, two slots, migrations, 64 KiB limit
      bot.js             scripted player for tests and balance calibration
    render/              three.js view: procedural low-poly models, camera, effects
    ui/                  HUD, panels, FTUE state machine
    i18n/strings.js      English string table, $ and kg formatting
    audio/sfx.js         synthesised Web Audio effects, follows platform mute
    platform/            Playables SDK / web adapter, telemetry
```

- The simulation never touches the DOM, three.js, audio or the wall clock. The same commands at
  the same ticks always give the same state, and a test replays a full level to prove it.
- Every number comes from `data/*.json` through `generated/defs.js`. The prices, growth times
  and targets in the game are the same ones as in the bible tables.
- The 3D models are built by Python in Blender (`blender/`, `npm run assets`) and loaded as GLB.
  Rendering uses physically based materials, ACES tone mapping, sky lighting, soft shadows, wind
  on trees and grass, and instancing. Settings > Graphics picks Auto, Low, Medium or High; add
  `?quality=low|medium|high` to the URL to force a tier.

## Tests

```bash
npm test                         # 14 simulation tests, including the bot playthrough and save checks
node tools/e2e_level1.mjs        # 53 headless-browser checks (add --shots for screenshots)
node tools/package.mjs           # Playables bundle in dist/playables + zip, bundle rules
```

`e2e_level1.mjs` boots the game, plays all of Level 1 through the page, reloads from the save,
and checks telemetry. It also checks the Playables lifecycle against a stand-in SDK for both the
source and the packaged bundle: firstFrameReady first, loadData before gameReady and before any
save, onPause stops rendering, YouTube mute works both ways, and the language comes from the
platform. Last, it checks phone portrait layout, 44 px tap targets, and that the game makes no
outside network requests.

## Known limits of this build

- There is no music yet, only synthesised effects.
- `game.js` in the bundle is 646 KiB, above the 512 KiB per-file SHOULD. three.js is most of that, so tree-shaking it is the next step.
- Level 2 is not built. After Level 1 the player can keep playing in the woodlot.
