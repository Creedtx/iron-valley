// Platform adapter (bible Ch. 29-30): one interface, two implementations.
// - Playables: the YouTube Playables SDK (window.ytgame), loaded by the page before any game script.
// - Web: localStorage + Page Visibility, for the plain browser build and local testing.
const SAVE_KEY = 'woodland-empire.save';
const PREFS_KEY = 'woodland-empire.prefs';

function webAdapter() {
  const pauseCbs = [], resumeCbs = [];
  document.addEventListener('visibilitychange', () => (document.hidden ? pauseCbs : resumeCbs).forEach((cb) => cb()));
  const ls = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); return true; } catch { return false; } },
  };
  return {
    name: 'web',
    firstFrameReady() {},
    gameReady() {},
    async load() { return ls.get(SAVE_KEY); },
    async save(str) { if (!ls.set(SAVE_KEY, str)) throw new Error('storage unavailable'); },
    onPause(cb) { pauseCbs.push(cb); },
    onResume(cb) { resumeCbs.push(cb); },
    audioEnabled() { return true; },
    onAudioChange() {},
    async language() { return navigator.language || 'en'; },
    prefs: { get: () => ls.get(PREFS_KEY), set: (v) => ls.set(PREFS_KEY, v) },
  };
}

function playablesAdapter(yt) {
  let loaded = false;
  // Preferences travel inside the save string on Playables (no other storage is guaranteed).
  let prefsCache = null;
  return {
    name: 'playables',
    firstFrameReady() { yt.game.firstFrameReady(); },
    gameReady() { yt.game.gameReady(); },
    async load() { const s = await yt.game.loadData(); loaded = true; return s || null; },
    async save(str) {
      if (!loaded) throw new Error('saveData before loadData');
      await yt.game.saveData(str);
    },
    onPause(cb) { yt.system.onPause(cb); },
    onResume(cb) { yt.system.onResume(cb); },
    audioEnabled() { return yt.system.isAudioEnabled(); },
    onAudioChange(cb) { yt.system.onAudioEnabledChange(cb); },
    async language() { try { return await yt.system.getLanguage(); } catch { return 'en'; } },
    prefs: { get: () => prefsCache, set: (v) => { prefsCache = v; return true; } },
    logError(msg) { try { yt.health?.logError?.(String(msg)); } catch { /* ignore */ } },
  };
}

export function createPlatform() {
  const yt = typeof window !== 'undefined' ? window.ytgame : null;
  return yt && yt.IN_PLAYABLES_ENV ? playablesAdapter(yt) : webAdapter();
}
