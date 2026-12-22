// The base for the Act IV plans (Levels 13-16): the real works at the end of Level 12, loaded from a saved game, rendered
// straight down to scale, with everything solid, the way points and the work spots written out beside it.
//   node tools/plan_act4_base.mjs <url> <outDir> <saveFile> [x0 z0 x1 z1] [pxPerMetre]
import fs from 'node:fs'; import path from 'node:path'; import { openWorks } from './level_base.mjs';
const [url, out, save, X0 = '-46', Z0 = '-30', X1 = '66', Z1 = '34', PPM = '24'] = process.argv.slice(2), R = [+X0, +Z0, +X1, +Z1], W = Math.round((R[2] - R[0]) * +PPM), H = Math.round((R[3] - R[1]) * +PPM);
const { b, p, ev, errs } = await openWorks(url, out, save);
await ev(() => { const v = window.__iv; v.hold = true; while (v.cardOpen) v.nextCard(); v.closeOffice(); v.setWx('clear'); for (let i = 0; i < 60; i++) { while (v.cardOpen) v.nextCard(); v.step(.05); } v.rebuildNav(); });
const data = await ev(() => { const v = window.__iv, N = v.navGraph(), r = q => +q.toFixed(2);
  return { col:[...v.COL.entries()].map(([k, b]) => [String(k), b.map(r)]), nav:N.map(q => [r(q.x), r(q.z)]), lane:v.LANE4, lane12:v.LANE12 || null, spots:Object.fromEntries(Object.entries(v.P).filter(([, q]) => Array.isArray(q) && typeof q[0] === 'number').map(([k, q]) => [k, q.slice(0, 2)])),
    trees:(v.M.trees || []).filter(t => t.visible).map(t => [r(t.position.x), r(t.position.z)]), site:v.siteBounds(), pads:v.PADS.map(q => [q.id, q.lv, q.at]), level:v.S.level, ofBox:v.OF_BOX, staff:v.S.staff.length }; });
fs.writeFileSync(path.join(out, 'base.json'), JSON.stringify(data));
const png = await ev(([R, W, H]) => { const v = window.__iv, T = v.THREE; v.paused = true; for (const c of [...v.staffObj.values(), v.owner]) if (c.o) c.o.visible = false;
  const cam = new T.OrthographicCamera(-(R[2] - R[0]) / 2, (R[2] - R[0]) / 2, (R[3] - R[1]) / 2, -(R[3] - R[1]) / 2, 1, 300); cam.position.set((R[0] + R[2]) / 2, 120, (R[1] + R[3]) / 2); cam.up.set(0, 0, -1); cam.lookAt((R[0] + R[2]) / 2, 0, (R[1] + R[3]) / 2); cam.updateMatrixWorld(true);
  const fog = v.scene.fog; v.scene.fog = null; const lights = []; v.scene.traverse(o => { if (o.isDirectionalLight && o.castShadow) { lights.push(o); o.castShadow = false; } });
  const r = v.renderer; r.setPixelRatio(1); r.setSize(W, H, false); r.setRenderTarget(null); r.render(v.scene, cam); return r.domElement.toDataURL('image/png'); }, [R, W, H]);
fs.writeFileSync(path.join(out, 'base.png'), Buffer.from(png.split(',')[1], 'base64')); fs.writeFileSync(path.join(out, 'base_rect.json'), JSON.stringify({ R, PPM:+PPM, W, H }));
console.log('base', W, H, 'solid', data.col.length, 'way points', data.nav.length, 'level', data.level, 'staff', data.staff, 'errors', errs.length, errs.slice(0, 3).join(' | ')); await b.close();
