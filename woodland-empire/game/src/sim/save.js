// Save format (bible Ch. 31): versioned, checksummed, two slots, migrations, compact plots.
// The stored string holds the new slot and the previous good one; if the newest fails its
// checksum the loader falls back to the older slot instead of losing the game.
import { SAVE_VERSION } from './sim.js';

const TABLE = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; }
  return t;
})();
export function crc32(str) {
  let c = 0xffffffff;
  for (let i = 0; i < str.length; i++) {
    const code = str.charCodeAt(i);
    c = TABLE[(c ^ (code & 0xff)) & 0xff] ^ (c >>> 8);
    c = TABLE[(c ^ (code >>> 8)) & 0xff] ^ (c >>> 8);
  }
  return ((c ^ 0xffffffff) >>> 0).toString(16).padStart(8, '0');
}

export const SAVE_LIMIT_BYTES = 64 * 1024;

/** Migrations: MIGRATIONS[n] turns a version-n state into version n+1. */
export const MIGRATIONS = {};

function pack(state) {
  const { plots, ...rest } = state;
  return { ...rest, plots: plots.map((p) => [p.open ? 1 : 0, p.sp, Math.round(p.prog * 1e4) / 1e4, p.wStage, Math.round(p.stump * 10) / 10]) };
}
function unpack(obj) {
  const { plots, ...rest } = obj;
  return { ...rest, plots: plots.map((a, id) => ({ id, open: !!a[0], sp: a[1], prog: a[2], wStage: a[3], stump: a[4] })) };
}

export function migrate(data, migrations = MIGRATIONS, target = SAVE_VERSION) {
  let cur = data;
  while (cur.v < target) {
    const m = migrations[cur.v];
    if (!m) throw new Error(`no migration from save v${cur.v}`);
    cur = m(cur);
  }
  if (cur.v > target) throw new Error(`save v${cur.v} is newer than this build (v${target})`);
  return cur;
}

function makeSlot(state, wall) {
  const data = JSON.stringify(pack(state));
  return { v: state.v, wall, crc: crc32(data), data };
}

/** Serialise: new slot first, previous good slot kept as fallback. */
export function serialize(state, previousString = null, wall = 0) {
  const slot = makeSlot(state, wall);
  let prev = null;
  if (previousString) {
    try { const o = JSON.parse(previousString); prev = o.slots?.[0] && verify(o.slots[0]) ? o.slots[0] : null; } catch { prev = null; }
  }
  let out = JSON.stringify({ game: 'woodland-empire', slots: prev ? [slot, prev] : [slot] });
  if (out.length > SAVE_LIMIT_BYTES) out = JSON.stringify({ game: 'woodland-empire', slots: [slot] });
  if (out.length > SAVE_LIMIT_BYTES) throw new Error(`save too large: ${out.length} bytes`);
  return out;
}

function verify(slot) { return slot && typeof slot.data === 'string' && crc32(slot.data) === slot.crc; }

/** Returns { state, slot: 0|1, wall } or null when there is no usable save. */
export function deserialize(str, migrations = MIGRATIONS) {
  if (!str) return null;
  let o;
  try { o = JSON.parse(str); } catch { return null; }
  if (!o || o.game !== 'woodland-empire' || !Array.isArray(o.slots)) return null;
  for (let i = 0; i < o.slots.length; i++) {
    const slot = o.slots[i];
    if (!verify(slot)) continue;
    try {
      const state = migrate(unpack(JSON.parse(slot.data)), migrations);
      return { state, slot: i, wall: slot.wall || 0 };
    } catch { /* try the older slot */ }
  }
  return null;
}
