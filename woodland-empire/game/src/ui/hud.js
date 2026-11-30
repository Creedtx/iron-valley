// DOM HUD and panels (bible Ch. 26). Reads view data, sends player intents through callbacks.
import { t, fmtNum, fmtTime, fmtMoney, fmtPerKg, fmtKg } from '../i18n/strings.js';
import { objectiveProgress, objectiveTarget, levelNet, pileTotal, pricePerKg, pileKg, carryCapacity } from '../sim/sim.js';
import { seasonOf } from '../sim/world.js';

const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const MENTOR_SVG = '<svg class="face" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="20" fill="#E8EEF2"/><path d="M8 38 q12 -10 24 0 z" fill="#8C3B32"/><circle cx="20" cy="20" r="10.5" fill="#c68a5e"/><path d="M9.5 18 q1 -10 10.5 -10 q9.5 0 10.5 10 q-2 -5 -10.5 -5.5 q-8.5 0.5 -10.5 5.5 z" fill="#B8B8B4"/><circle cx="16" cy="20" r="2.6" fill="none" stroke="#3a3a3a" stroke-width="1"/><circle cx="24" cy="20" r="2.6" fill="none" stroke="#3a3a3a" stroke-width="1"/><path d="M18.6 20 h2.8" stroke="#3a3a3a" stroke-width="1"/><circle cx="16" cy="20" r="0.9" fill="#222"/><circle cx="24" cy="20" r="0.9" fill="#222"/><path d="M16 25.5 q4 3 8 0" stroke="#7a4a35" stroke-width="1.2" fill="none" stroke-linecap="round"/></svg>';

export class Hud {
  constructor(root, world, actions) {
    this.world = world;
    this.a = actions;
    this.root = root;
    this.objOpen = false;
    this.lastKey = '';
    root.innerHTML = `
      <div class="hud" id="topbar">
        <div class="chip" id="cash" aria-live="polite"><small data-t="hud.cash"></small><b id="cashV">0</b><small id="perMin"></small></div>
        <div class="chip" id="levelChip"><div class="name" id="levelName"></div><div class="progress" role="progressbar" aria-valuemin="0" aria-valuemax="100" id="levelBar"><i></i></div><small id="levelText"></small><small id="day"></small></div>
        <button class="chip" id="settingsBtn" aria-label="Settings">⚙️</button>
      </div>
      <div class="hud" id="objective"><div class="chip"><div class="check" id="objCheck">1</div><div class="text"><b id="objText"></b><small id="objProg"></small><div class="list" id="objList"></div></div><button id="showMe" data-t="btn.showMe"></button></div></div>
      <div class="hud" id="toasts" aria-live="polite"></div>
      <div class="hud" id="mentor" hidden><div class="bubble">${MENTOR_SVG}<div><b data-t="mentor.name"></b><span id="mentorText"></span></div></div></div>
      <div class="hud" id="bottombar">
        <button class="act" id="btnShop"><span class="ico">🛒</span><span data-t="btn.shop"></span></button>
        <button class="act" id="btnPlantRow" hidden><span class="ico">🌱</span><span data-t="btn.plantRow"></span></button>
        <button class="act primary" id="btnSell" hidden><span class="ico">🪵</span><span id="sellLbl"></span></button>
        <button class="act" id="btnCancel" hidden><span class="ico">✋</span><span data-t="btn.cancel"></span></button>
      </div>
      <div id="pointer" hidden aria-hidden="true">👇</div>
      <div id="scrim" hidden></div>
      <section class="sheet" id="sheet" hidden role="dialog" aria-modal="true" aria-labelledby="sheetTitle"></section>`;
    this.$ = (id) => root.querySelector(`#${id}`);
    this.$('settingsBtn').onclick = () => this.openSettings();
    this.$('btnShop').onclick = () => this.openShop();
    this.$('btnSell').onclick = () => this.openSell();
    this.$('btnPlantRow').onclick = () => this.a.plantRow();
    this.$('btnCancel').onclick = () => this.a.cancel();
    this.$('showMe').onclick = () => this.a.showMe();
    this.$('objective').onclick = (e) => { if (e.target.id !== 'showMe') { this.objOpen = !this.objOpen; this.$('objective').classList.toggle('open', this.objOpen); } };
    this.$('scrim').onclick = () => this.closeSheet();
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && this.sheetOpen) { this.closeSheet(); e.stopPropagation(); } });
    this.translate();
  }

  translate() {
    document.documentElement.lang = 'en';
    document.documentElement.dir = 'ltr';
    this.root.querySelectorAll('[data-t]').forEach((el) => { el.textContent = t(el.dataset.t); });
    this.$('settingsBtn').setAttribute('aria-label', t('btn.settings'));
    this.lastKey = '';
  }

  // ------------------------------------------------------------ per-frame (throttled)
  render(state, view) {
    const w = this.world;
    this.$('cashV').textContent = fmtMoney(state.cash);
    this.$('perMin').textContent = t('hud.perMin', { v: `${view.perMin >= 0 ? '+' : ''}${fmtMoney(view.perMin)}` });
    this.$('levelName').textContent = t('hud.level', { n: state.level, name: t(`level.${state.level}.name`) });
    const topH = this.$('topbar').getBoundingClientRect().bottom;
    this.$('objective').style.top = `${Math.round(topH + 8)}px`;
    this.$('toasts').style.top = `${Math.round(topH + 8)}px`;
    const fin = w.level.objectives[w.level.objectives.length - 1];
    const net = Math.max(0, levelNet(state));
    const pct = Math.min(100, (net / fin.qty) * 100);
    this.$('levelBar').querySelector('i').style.width = `${pct}%`;
    this.$('levelBar').setAttribute('aria-valuenow', Math.round(pct));
    this.$('levelText').textContent = t('hud.target', { v: fmtMoney(net), target: fmtMoney(fin.qty) });
    const se = seasonOf(w, state.tick);
    this.$('day').textContent = t('hud.day', { d: se.day + 1, season: t(`season.${se.season}`) });
    // Objective card
    const cur = view.objective;
    const objs = w.level.objectives;
    if (cur) {
      const idx = objs.indexOf(cur);
      this.$('objCheck').textContent = String(idx + 1);
      this.$('objText').textContent = this.objLabel(cur);
      this.$('objProg').textContent = this.objProgress(state, cur);
    } else {
      this.$('objCheck').textContent = '✓'; this.$('objText').textContent = t('obj.done'); this.$('objProg').textContent = '';
    }
    this.$('objList').innerHTML = objs.map((o) => `<div class="${state.lvl.doneObj?.[o.id] ? 'done' : ''}">${esc(this.objLabel(o))} · ${esc(this.objProgress(state, o))}</div>`).join('');
    // Bottom actions
    const pile = pileTotal(state);
    const canSell = state.buyer.state === 'present' && pile > 0;
    this.$('btnSell').hidden = !canSell;
    this.$('sellLbl').textContent = `${t('btn.sell')} (${fmtKg(pileKg(w, state))})`;
    this.$('btnPlantRow').hidden = !(view.plantRow && (state.stats.planted + state.queue.filter((j) => j.k === 'plant').length >= 1 || view.highlight === 'plantRow'));
    this.$('btnCancel').hidden = state.queue.filter((j) => j.k !== 'pickup').length < 2;
    for (const [id, key] of [['btnShop', 'shop'], ['btnPlantRow', 'plantRow'], ['objective', 'objective']]) this.$(id).classList.toggle('pulse', view.highlight === key);
    // Mentor
    if (view.mentorKey) {
      this.$('mentor').hidden = false;
      if (this.lastKey !== view.mentorKey) { this.$('mentorText').textContent = t(view.mentorKey); this.lastKey = view.mentorKey; }
    } else this.$('mentor').hidden = true;
    if (this.sheetOpen === 'sell') this.fillSell(state);
    if (this.sheetOpen === 'shop') this.fillShop(state);
  }

  objLabel(o) {
    return t(`obj.${o.id}`, { n: fmtNum(o.qty ?? 0), money: fmtMoney(o.qty ?? 0) });
  }
  objProgress(state, o) {
    const w = this.world;
    const p = objectiveProgress(w, state, o), tg = objectiveTarget(o);
    if (o.type === 'net') return t('obj.progress', { p: fmtMoney(p), t: fmtMoney(tg) });
    if (o.unit === 'kg') return t('obj.progress', { p: fmtKg(p), t: fmtKg(tg) });
    return t('obj.progress', { p: fmtNum(p), t: fmtNum(tg) });
  }

  pointer(screen) {
    const p = this.$('pointer');
    if (!screen) { p.hidden = true; return; }
    p.hidden = false;
    const W = window.innerWidth, H = window.innerHeight;
    const x = Math.min(W - 24, Math.max(24, screen.x)), y = Math.min(H - 90, Math.max(110, screen.y));
    p.style.left = `${x}px`; p.style.top = `${y}px`;
    p.textContent = screen.onScreen ? '👇' : (screen.x < 0 ? '👈' : screen.x > W ? '👉' : screen.y < 0 ? '👆' : '👇');
  }

  toast(text, good = false) {
    const el = document.createElement('div');
    el.className = `toast${good ? ' good' : ''}`; el.textContent = text;
    this.$('toasts').appendChild(el);
    setTimeout(() => el.remove(), 2500);
    while (this.$('toasts').children.length > 3) this.$('toasts').firstChild.remove();
  }

  coin(from, amount) {
    if (!from) return;
    const el = document.createElement('div');
    el.className = 'coin'; el.textContent = `+${fmtMoney(amount)}`;
    el.style.left = `${from.x}px`; el.style.top = `${from.y}px`;
    document.body.appendChild(el);
    const to = this.$('cashV').getBoundingClientRect();
    requestAnimationFrame(() => { el.style.transform = `translate(${to.left - from.x}px, ${to.top - from.y}px) scale(.8)`; el.style.opacity = '0.2'; });
    setTimeout(() => el.remove(), 900);
  }

  // ------------------------------------------------------------ sheets
  openSheet(name, html) {
    this.sheetOpen = name;
    const s = this.$('sheet');
    s.innerHTML = html;
    s.hidden = false; this.$('scrim').hidden = false;
    s.querySelector('[data-close]')?.addEventListener('click', () => this.closeSheet());
    (s.querySelector('button:not([data-close])') || s.querySelector('[data-close]'))?.focus();
    this.a.sheetChanged?.(name);
  }
  closeSheet() {
    if (!this.sheetOpen) return;
    const was = this.sheetOpen;
    this.sheetOpen = null;
    this.$('sheet').hidden = true; this.$('scrim').hidden = true;
    this.a.sheetChanged?.(null, was);
    document.getElementById('game').focus();
  }
  head(titleKey) { return `<h2 id="sheetTitle">${esc(t(titleKey))}<button data-close aria-label="${esc(t('btn.close'))}">✕</button></h2>`; }

  openShop() { this.openSheet('shop', `${this.head('shop.title')}<div id="shopBody"></div>`); this.fillShop(this.a.state()); }
  fillShop(state) {
    const w = this.world;
    const body = this.$('sheet').querySelector('#shopBody');
    if (!body) return;
    const seed = w.d.species.poplar.seedling_cost;
    const rows = [`<div class="item"><span class="ico">🌱</span><div class="d"><b>${esc(t('shop.seedling'))}</b><small>${esc(t('shop.seedlingDesc', { c: fmtMoney(seed) }))}</small></div></div>`];
    const icons = { hand_trolley: '🛒', row2: '🌳' };
    for (const item of Object.values(w.shop)) {
      const owned = !!state.owned[item.key];
      const desc = t(`shop.${item.key}Desc`, { n: item.key === 'hand_trolley' ? w.d.vehicle.hand_trolley.capacity : 6 });
      rows.push(`<div class="item"><span class="ico">${icons[item.key] || '📦'}</span><div class="d"><b>${esc(t(`shop.${item.key}`))}</b><small>${esc(desc)}</small></div>
        <button class="btn" data-buy="${item.key}" ${owned || state.cash < item.cost ? 'disabled' : ''}>${owned ? esc(t('btn.owned')) : `${esc(t('btn.buy'))} · ${fmtMoney(item.cost)}`}</button></div>`);
    }
    const html = rows.join('');
    if (body.dataset.html !== html) {
      body.innerHTML = html; body.dataset.html = html;
      body.querySelectorAll('[data-buy]').forEach((b) => { b.onclick = () => this.a.buy(b.dataset.buy); });
    }
  }

  openSell() { this.openSheet('sell', `${this.head('sell.title')}<div id="sellBody"></div>`); this.fillSell(this.a.state()); }
  fillSell(state) {
    const body = this.$('sheet').querySelector('#sellBody');
    if (!body) return;
    const n = pileTotal(state);
    const kg = pileKg(this.world, state);
    const perKg = pricePerKg(this.world, 'poplar');
    const html = n > 0
      ? `<p>${esc(t('sell.body', { n, kg: fmtKg(kg), price: fmtPerKg(perKg) }))}</p><p class="muted">${esc(t('sell.total', { money: fmtMoney(kg * perKg) }))}</p><div class="seg"><button class="btn ghost" data-sell="1">${esc(t('btn.sellOne'))}</button><button class="btn" data-sell="all">${esc(t('btn.sellAll', { kg: fmtKg(kg) }))}</button></div>`
      : `<p class="muted">${esc(t('sell.empty'))}</p>`;
    if (body.dataset.html !== html) {
      body.innerHTML = html; body.dataset.html = html;
      body.querySelectorAll('[data-sell]').forEach((b) => { b.onclick = () => this.a.sell(b.dataset.sell === 'all' ? 'all' : 1); });
    }
  }

  openSettings() {
    const p = this.a.prefs();
    const seg = (key, opts) => `<div class="seg">${opts.map(([v, label]) => `<button data-pref="${key}" data-v="${v}" aria-pressed="${String(p[key]) === String(v)}">${esc(label)}</button>`).join('')}</div>`;
    this.openSheet('settings', `${this.head('settings.title')}
      <div class="row"><span>${esc(t('settings.quality'))}</span>${seg('quality', [['auto', t('quality.auto')], ['low', t('quality.low')], ['medium', t('quality.medium')], ['high', t('quality.high')]])}</div>
      <div class="row"><span>${esc(t('settings.sfx'))}</span>${seg('sfx', [[0, t('settings.off')], [0.4, '40%'], [0.8, '80%']])}</div>
      <div class="row"><span>${esc(t('settings.text'))}</span>${seg('text', [[1, '100%'], [1.25, '125%'], [1.5, '150%']])}</div>
      <div class="row"><span>${esc(t('settings.motion'))}</span>${seg('motion', [['full', t('settings.off')], ['reduced', t('settings.on')]])}</div>
      <div class="row"><span>${esc(t('settings.contrast'))}</span>${seg('contrast', [['normal', t('settings.off')], ['high', t('settings.on')]])}</div>
      <div class="row"><span class="muted">${esc(t('settings.resetWarn'))}</span><button class="btn ghost" id="resetBtn">${esc(t('btn.reset'))}</button></div>
      <p class="muted center">Woodland Empire · build ${esc(this.a.build)}</p>`);
    this.$('sheet').querySelectorAll('[data-pref]').forEach((b) => { b.onclick = () => { this.a.setPref(b.dataset.pref, b.dataset.v); this.openSettings(); }; });
    this.$('sheet').querySelector('#resetBtn').onclick = (e) => {
      if (e.target.dataset.armed) { this.a.reset(); this.closeSheet(); return; }
      e.target.dataset.armed = '1'; e.target.textContent = t('btn.confirmReset'); e.target.className = 'btn';
    };
  }

  openComplete(state, minutes) {
    const w = this.world;
    this.openSheet('complete', `<h2 id="sheetTitle">${esc(t('complete.title', { n: state.level }))}<button data-close aria-label="${esc(t('btn.close'))}">✕</button></h2>
      <p class="center"><b>${esc(t(`level.${state.level}.name`))}</b></p>
      <div class="stats">
        <div><small>${esc(t('complete.earned'))}</small><b>${fmtMoney(state.lvl.doneNet ?? levelNet(state))}</b></div>
        <div><small>${esc(t('complete.time'))}</small><b>${esc(fmtTime(minutes * 60))}</b></div>
        <div><small>${esc(t('complete.planted'))}</small><b>${fmtNum(state.stats.planted)}</b></div>
        <div><small>${esc(t('complete.harvested'))}</small><b>${fmtNum(state.stats.harvested)}</b></div>
        <div><small>${esc(t('complete.sold'))}</small><b>${fmtKg(state.stats.soldKg || 0)}</b></div>
      </div>
      <div class="item"><span class="ico">${MENTOR_SVG}</span><div class="d"><b>${esc(t('mentor.name'))}</b><small>“${esc(t('mentor.l1'))}”</small></div></div>
      <p class="muted center">${esc(t('complete.next'))}</p>
      <div class="center"><button class="btn" data-close>${esc(t('btn.keepPlaying'))}</button></div>`);
  }
  get carryCap() { return carryCapacity(this.world, this.a.state()); }
}
