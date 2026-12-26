// The solid boxes of a site: name -> [x0, z0, x1, z1]. It is a Map like any other, with a grid over it, so "what is solid
// here?" looks at the few boxes near the point and not at all of them. Before build 0.63 every such question went through
// the whole table: at Level 12 (448 boxes) that was half the time of every step of the game.
// A cell lists every box that reaches it or comes within NEAR of it, in the order the boxes were added (the order the Map
// itself is read in), so the answers are the ones the whole table gives, for any question of a point and up to NEAR round it.
const CELL = 1, NEAR = .75, cellOf = (ix, iz) => (ix + 4096) * 8192 + iz + 4096, NONE = Object.freeze([]);
export class Boxes extends Map {
  constructor(walkThru){ super(); this.thru = walkThru || (() => false); this.grid = new Map(); this.ent = new Map(); this.seq = 0; this.flat = null; this.ver = 0; }
  cells(b, fn){ const x1 = Math.floor((b[2] + NEAR) / CELL), z0 = Math.floor((b[1] - NEAR) / CELL), z1 = Math.floor((b[3] + NEAR) / CELL);
    for (let ix = Math.floor((b[0] - NEAR) / CELL); ix <= x1; ix++) for (let iz = z0; iz <= z1; iz++) fn(cellOf(ix, iz)); }
  unlist(e){ this.cells(e.b, c => { const l = this.grid.get(c), i = l ? l.indexOf(e) : -1; if (i >= 0) { if (l.length === 1) this.grid.delete(c); else l.splice(i, 1); } }); }
  // ver: counts the changes to what stands still (not the lorries, trolleys and the car, which come and go, nor the shut gates), for the ground map of way.js
  still(k){ return !this.thru(k) && !k.startsWith('gateShut') && !k.startsWith('crLeg'); }   // (crLeg: the shipyard crane's legs, on their rails)
  set(k, b){ this.flat = null; const was = this.ent.get(k); if (was) this.unlist(was); if (this.still(k) && !(was && was.b.every((n, i) => n === b[i]))) this.ver++;
    const e = { k, b:[b[0], b[1], b[2], b[3]], s:was ? was.s : ++this.seq, thru:this.thru(k) }; this.ent.set(k, e);   // a box set again keeps its place in the order, as in a Map
    this.cells(e.b, c => { const l = this.grid.get(c); if (!l) { this.grid.set(c, [e]); return; } let i = l.length; while (i && l[i - 1].s > e.s) i--; l.splice(i, 0, e); });
    return super.set(k, b); }
  delete(k){ this.flat = null; const e = this.ent.get(k); if (e) { this.unlist(e); this.ent.delete(k); if (this.still(k)) this.ver++; } return super.delete(k); }
  clear(){ this.flat = null; this.ver++; this.grid.clear(); this.ent.clear(); super.clear(); }
  // every box but the lorries' (they come and go, the way search looks at them itself), as plain numbers in a row: a sight line is
  // tested against all of them, and a way search tests thousands of lines (0.68: a second and more on a phone)
  row(){ if (this.flat) return this.flat; const a = this.flat = new Float64Array(this.ent.size * 4); let n = 0;
    for (const e of this.ent.values()) { if (e.k === 'truck' || e.k === 'supply') continue; a[n++] = e.b[0]; a[n++] = e.b[1]; a[n++] = e.b[2]; a[n++] = e.b[3]; }
    return n < a.length ? (this.flat = a.slice(0, n)) : a; }
  // the boxes on or within NEAR of a point, oldest first: { k, b, s, thru }
  at(x, z){ return this.grid.get(cellOf(Math.floor(x / CELL), Math.floor(z / CELL))) || NONE; }
}
