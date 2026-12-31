/* =====================================================================
   EVERYTHING A LEVEL HAS TO OFFER (build 0.86)
   The player's rule: a level's charter is only complete when everything
   it opens has been bought and everything it can improve has been
   improved. Two lines on every charter from Level 1 to Level 15 count
   it, from the very lists the game sells from (PADS, PLOTS, UPGRADES,
   REFIT), so whatever a later build adds is in the count by itself.

   - "Unlock everything": every price plate, every plot of land, every
     building, machine and yard piece that belongs to this level.
   - "Upgrade everything": every step of the Upgrades page that is open
     at this level, and the tier 2 (Level 6) and tier 3 (Level 10)
     refits of the five machines.
   What an older save left out on the levels before is asked for as well.
   What a choice of the player's has closed (the fixed-price supply,
   without Dolores Marsh's contract) is not asked for. People, training,
   research projects and adverts have lines of their own or are free.
   ===================================================================== */
export function makeGoals(G){
  const X = {}, S = () => G.S, L = () => G.S.level;
  const NEVER = new Set(['coffee']);   // a plate that is not on offer any more
  // things that keep their state in a place of their own: 0 not bought, 1 the men are at it, 2 it stands
  const OWN = { mill:() => S().lv2.mill, wh:() => S().lv2.wh, press:() => S().lv3.press, saw2:() => S().lv4.saw2, mill2:() => S().l5.mill2, fork:() => G.forkOwned() ? 2 : 0, offices:() => S().l5.of && S().l5.of.st >= 1 ? 2 : 0 };
  const state = p => OWN[p.id] ? Math.min(2, OWN[p.id]() || 0) : S().restored[p.id] ? 2 : G.W.going(p.id) ? 1 : 0;
  // what has to happen before a plate opens, in the player's words
  const WAIT = { lights:'After the first order', paint:'After the first order', yard:'After two orders', urn:'After two orders', windows:'After the lights', counter:'After the first gate customer', car:'After the first sales trip', awning:'After the pipe machine', lanes:'After the pipe machine', wh:() => `After ${G.WH_PIPES} pipes shipped`,
    bell:'After the trade counter', window:'After the counter bell', press:'After the North field', fork:'After the scrapyard', saw2:'After the scrapyard', mill2:'After Ada\'s corner plot', offices:'After the Mill Road field', furnace:'After the heavy-duty supply', shutters:'After Mr. Quill\'s call on Wednesday', conv1:'The rollers come on Tuesday', conv2:'After conveyor 1', conv3:'After conveyor 2',
    ncanteen:'After the night agreement', late10:'After the night agreement', trustland8:'Sign the Trust\'s deed first', sandstore:'After the opening', grandstand:'After the first tank', gallery:'After the laboratory' };
  const NEED = { warehouse:'After the warehouse', field:'After the North field', gen2:'After Generator Mk II' };
  const name = id => { const p = G.PADS.find(q => q.id === id); return p ? p.label[0].toLowerCase() + p.label.slice(1) : ''; };
  const why = p => { if (p.work && p.work.needs) { const n = p.work.needs.find(q => !S().restored[q]); if (n && name(n)) return `After ${name(n)}`; } const w = WAIT[p.id]; return w ? typeof w === 'function' ? w() : w : 'Later at this level'; };
  function things(){
    const out = [], open = new Set(G.visiblePads().map(p => p.id));
    for (const p of G.PADS) { if (NEVER.has(p.id)) continue; const st = state(p); out.push({ id:p.id, lv:p.lv || (p.work && p.work.lv) || 1, name:p.label, st, left:p.price - (S().padPaid[p.id] || 0), open:open.has(p.id), why:why(p), pick:'pad:' + p.id, tab:p.id === 'trustland8' && !open.has(p.id) ? 'finance' : null }); }
    for (const id in G.PLOTS) { const pl = G.PLOTS[id], q = S().plots[id]; out.push({ id:'plot:' + id, lv:pl.lv, name:pl.name, st:q && q.st >= 1 ? 2 : 0, left:G.offerPrice(id, 'neg'), open:L() >= pl.lv, why:'', pick:pl.office ? null : 'plot:' + id, tab:pl.office ? 'town' : null }); }
    const e = S().l8, t = S().l12;
    out.push({ id:'dairy', lv:8, name:'The old dairy plot', st:e && e.plot ? 2 : 0, left:e && e.krane.price || G.DAIRY_PRICE, open:!!(e && e.krane.st === 1), why:'It is for sale on Thursday', pick:'dairy' });
    out.push({ id:'store8', lv:8, name:'Beam store', st:e && e.pad ? 2 : 0, left:15000, open:!!(e && e.zonesShown), why:'Its zones are marked out on Thursday', tab:'plant' });
    out.push({ id:'sub12', lv:12, name:'Second substation', st:t ? Math.min(2, t.sub || 0) : 0, left:G.SUB_PRICE, open:!!(t && G.built12()), why:'After the meadow yard', tab:'plant' });
    return out; }
  // ---- improvements: rows of [name, steps bought, steps there are, price of the next, can it be bought now, what it waits for]
  const inPlay = u => u.need !== 'contract' || !!(S().l8 && S().l8.contract), most = (u, lv) => (u.lv || 1) <= lv && inPlay(u) ? G.maxSteps(u, lv) : 0, refitMost = lv => lv >= 10 ? 2 : lv >= 6 ? 1 : 0;
  function steps(lv){ const out = [];
    for (const u of G.UPGRADES) { const max = most(u, lv); if (max > 0) { const own = Math.min(max, S().up[u.id] || 0); out.push({ id:u.id, name:u.name, own, max, cost:own < max ? G.stepCost(u, own) : 0, open:G.upgVisible(u), why:G.STANDS[u.id] && !G.STANDS[u.id][0]() ? `After ${G.STANDS[u.id][1]}` : NEED[u.need] || 'Later at this level', tab:'upgrades' }); } }
    const r = refitMost(lv); if (r) for (const k in G.REFIT) { const R = G.REFIT[k], own = Math.min(r, G.tierOf(k) - 1), has = R.has(), busy = S().l6.refit && S().l6.refit.k === k; out.push({ id:'tier:' + k, name:`${R.name}, tier ${own + 2 > r + 1 ? r + 1 : own + 2} refit`, own, max:r, cost:own < r ? own ? G.t3Price(k) : R.price : 0, open:has && !busy && !S().l6.refit && (own < 1 || G.t3Open()), busy, why:busy ? 'The men are at it' : !has ? 'Once the machine stands' : own >= 1 && !G.t3Open() ? 'From Thursday' : 'After the refit that is under way', tab:'plant' }); }
    return out; }
  const sum = (a, f) => a.reduce((n, q) => n + f(q), 0);
  // what was there on the level's first morning, so that each level counts its own things from 0 (a save from an older build: what belongs to the levels before)
  function base(){ const g = S().goal; if (g && g.lv === L()) return g; return S().goal = { lv:L(), u:things().filter(q => q.lv < L() && q.st >= 2).length, g:L() > 1 ? sum(steps(L() - 1), q => q.own) : 0 }; }
  let memo = null;
  const now = () => { const key = `${G.T}|${S().cash}|${L()}|${Object.keys(S().restored).length}`; if (memo && memo.key === key) return memo; const b = base(), t = things().filter(q => q.lv <= L()), s = steps(L());
    return memo = { key, unlock:{ n:t.filter(q => q.st >= 2).length - b.u, need:t.length - b.u, left:t.filter(q => q.st < 2) }, upgrade:{ n:sum(s, q => q.own) - b.g, need:sum(s, q => q.max) - b.g, left:s.filter(q => q.own < q.max) } }; };
  X.fresh = () => { memo = null; };
  X.unlock = () => now().unlock; X.upgrade = () => now().upgrade;
  // the next improvement he can well afford: the cheapest, with a cushion left for wages and material
  // while a machine or a building the level is about waits for its money, that comes first: nothing is recommended that would put it off
  const MAIN = new Set(['mill', 'wh', 'press', 'saw2', 'mill2']), saving = () => things().filter(q => q.open && !q.st && q.lv <= L() && (MAIN.has(q.id) || G.PADS.some(p => p.id === q.id && p.work && p.work.req))).reduce((a, q) => Math.max(a, q.left), 0);
  X.next = () => { const c = S().cash - saving(), a = X.upgrade().left.filter(q => q.open && c >= q.cost * 1.25 + 40 * L()).sort((p, q) => p.cost - q.cost); return a[0] || null; };
  // the two lines of the charter
  X.lines = [
    { id:'all', k:'Growth', text:'Unlock everything at this level', get need(){ return Math.max(1, X.unlock().need); }, get:() => X.unlock().need > 0 ? X.unlock().n : 1, goal:'unlock' },
    { id:'ups', k:'Growth', text:'Upgrade everything at this level', get need(){ return Math.max(1, X.upgrade().need); }, get:() => X.upgrade().need > 0 ? X.upgrade().n : 1, goal:'upgrade' },
  ];
  // what is still missing, for the charter's page: [name, price or what it waits for, what the button does, its word]
  X.rows = kind => { const c = S().cash;
    if (kind === 'unlock') { const a = X.unlock().left.sort((p, q) => q.st - p.st || q.open - p.open || p.left - q.left); return a.map(q => q.st === 1 ? [q.name, 'Being built'] : !q.open ? [q.name, q.why, q.tab ? 'tab:' + q.tab : null, 'Go to'] : [q.name, q.left > 0 ? G.fmt(q.left) : 'Free', c < q.left ? null : q.tab ? 'tab:' + q.tab : q.pick, q.tab ? 'Go to' : 'Show me']); }
    const a = X.upgrade().left.sort((p, q) => q.open - p.open || p.cost - q.cost); return a.map(q => [`${q.name}${q.max - q.own > 1 && !/^tier:/.test(q.id) ? `, ${q.max - q.own} steps` : ''}`, q.open ? G.fmt(q.cost) : q.why, q.open && c >= q.cost ? 'tab:' + q.tab : null, 'Go to']); };
  return X;
}
