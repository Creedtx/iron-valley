// Synthesised sound effects (Web Audio) - no audio files to download or license.
// Buses: master > sfx / ambience (bible Ch. 25). Starts only after a user gesture and follows the
// platform mute state in both directions.
export class Sfx {
  constructor() {
    this.ctx = null;
    this.volume = 0.8;
    this.platformOn = true;
    this.voices = 0;
    this.nextBird = 0;
  }
  unlock() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    this.ctx = new AC();
    this.master = this.ctx.createGain();
    this.master.connect(this.ctx.destination);
    this.sfx = this.ctx.createGain(); this.sfx.connect(this.master);
    this.amb = this.ctx.createGain(); this.amb.gain.value = 0.25; this.amb.connect(this.master);
    this.noiseBuf = this.ctx.createBuffer(1, this.ctx.sampleRate, this.ctx.sampleRate);
    const d = this.noiseBuf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    this.apply();
  }
  setVolume(v) { this.volume = v; this.apply(); }
  setPlatformEnabled(on) { this.platformOn = on; this.apply(); }
  suspend() { this.ctx?.suspend(); }
  resume() { if (this.platformOn) this.ctx?.resume(); }
  apply() {
    if (!this.ctx) return;
    this.master.gain.setTargetAtTime(this.platformOn ? this.volume : 0, this.ctx.currentTime, 0.02);
  }
  get on() { return !!this.ctx && this.platformOn && this.volume > 0 && this.ctx.state === 'running'; }

  tone(freq, dur, { type = 'sine', gain = 0.2, slide = 0, delay = 0, bus } = {}) {
    if (!this.on || this.voices > 24) return;
    const t0 = this.ctx.currentTime + delay;
    const o = this.ctx.createOscillator(), g = this.ctx.createGain();
    o.type = type; o.frequency.setValueAtTime(freq, t0);
    if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(20, freq + slide), t0 + dur);
    g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(gain, t0 + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g); g.connect(bus || this.sfx);
    this.voices++; o.onended = () => this.voices--;
    o.start(t0); o.stop(t0 + dur + 0.02);
  }
  noise(dur, { freq = 1200, q = 1, gain = 0.2, delay = 0, type = 'bandpass' } = {}) {
    if (!this.on || this.voices > 24) return;
    const t0 = this.ctx.currentTime + delay;
    const s = this.ctx.createBufferSource(); s.buffer = this.noiseBuf;
    const f = this.ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q;
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(gain, t0 + 0.005); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    s.connect(f); f.connect(g); g.connect(this.sfx);
    this.voices++; s.onended = () => this.voices--;
    s.start(t0, Math.random() * 0.5); s.stop(t0 + dur + 0.02);
  }
  play(name) {
    const r = 1 + (Math.random() - 0.5) * 0.08;
    switch (name) {
      case 'tap': this.tone(660 * r, 0.06, { type: 'triangle', gain: 0.08 }); break;
      case 'plant': this.noise(0.12, { freq: 300, gain: 0.25 }); this.tone(520 * r, 0.12, { gain: 0.12, slide: 300, delay: 0.08 }); break;
      case 'water': this.noise(0.5, { freq: 2500, q: 0.6, gain: 0.12, type: 'highpass' }); break;
      case 'chop': this.noise(0.08, { freq: 900 * r, q: 3, gain: 0.35 }); this.tone(180 * r, 0.06, { type: 'square', gain: 0.05 }); break;
      case 'fall': this.tone(140, 0.6, { type: 'sawtooth', gain: 0.05, slide: -60 }); this.noise(0.35, { freq: 150, gain: 0.4, delay: 0.55 }); break;
      case 'stack': this.tone(220 * r, 0.08, { type: 'triangle', gain: 0.2 }); this.tone(330 * r, 0.08, { type: 'triangle', gain: 0.15, delay: 0.07 }); break;
      case 'coin': this.tone(1320, 0.12, { gain: 0.15 }); this.tone(1760, 0.25, { gain: 0.15, delay: 0.08 }); break;
      case 'buy': [523, 659, 784].forEach((f, i) => this.tone(f, 0.25, { type: 'triangle', gain: 0.14, delay: i * 0.07 })); break;
      case 'objective': [659, 784, 1046].forEach((f, i) => this.tone(f, 0.3, { gain: 0.16, delay: i * 0.1 })); break;
      case 'level': [523, 659, 784, 1046, 1318].forEach((f, i) => this.tone(f, 0.45, { type: 'triangle', gain: 0.18, delay: i * 0.12 })); break;
      case 'reject': this.tone(160, 0.15, { type: 'square', gain: 0.06 }); break;
      case 'donkey': this.tone(420, 0.25, { type: 'sawtooth', gain: 0.05, slide: 200 }); this.tone(300, 0.35, { type: 'sawtooth', gain: 0.05, slide: -120, delay: 0.25 }); break;
      default: break;
    }
  }
  /** Called every frame; occasional bird chirps on the ambience bus. */
  ambience(now) {
    if (!this.on || now < this.nextBird) return;
    this.nextBird = now + 3 + Math.random() * 6;
    const f = 2200 + Math.random() * 1600;
    for (let i = 0; i < 2 + Math.floor(Math.random() * 3); i++) this.tone(f, 0.09, { gain: 0.06, slide: 600, delay: i * 0.13, bus: this.amb });
  }
}
