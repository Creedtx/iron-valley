// Telemetry (bible Ch. 34): game-state events only, no personal data. Events go to an in-memory
// ring (readable by tests and the debug overlay); a real sink can be attached when the platform
// offers one. Nothing leaves the device in this build.
export class Telemetry {
  constructor({ build, debug = false } = {}) {
    this.build = build;
    this.debug = debug;
    this.events = [];
    this.sinks = [];
    this.frameTimes = [];
  }
  track(name, params = {}) {
    const e = { name, t: Math.round(performance.now()), ...params };
    this.events.push(e);
    if (this.events.length > 500) this.events.shift();
    for (const s of this.sinks) { try { s(e); } catch { /* sinks never break the game */ } }
    if (this.debug) console.debug('[telemetry]', e);
  }
  frame(ms) {
    this.frameTimes.push(ms);
    if (this.frameTimes.length >= 600) this.flushPerf();
  }
  flushPerf(extra = {}) {
    if (!this.frameTimes.length) return;
    const fps = this.frameTimes.map((m) => 1000 / Math.max(1, m)).sort((a, b) => a - b);
    const q = (p) => Math.round(fps[Math.floor(p * (fps.length - 1))]);
    const heap = performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null;
    this.track('perf_sample', { fps_p10: q(0.1), fps_p50: q(0.5), heap_mb: heap, ...extra });
    this.frameTimes = [];
  }
}
