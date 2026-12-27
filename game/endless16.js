// LEVEL 16: WHAT GOES ON FOR EVER (Bible v2.0 18.7; build 0.67). The weekly contract series, the medals of factory excellence, the
// works' records, the legacy collection, the town's four projects and the show weekends. Plain numbers and rules only: nothing here
// knows the game. No task here is ever owed: nothing is lost by leaving it, and nothing can be bought with real money.

/* ================================================================= what the works sends out, by the name the series ask for */
// k: [one, many, what it takes to be able to make it, the fewest worth asking for, what one is worth to the reward (value points)]
export const THINGS = {
  crate:['crate', 'crates', 1, 30, 1], pipe:['pipe', 'pipes', 2, 24, 2], tool:['tool', 'tools', 3, 16, 4], valve:['valve', 'valves', 9, 8, 30], part:['Grade A part', 'Grade A parts', 11, 12, 60], box:['container sealed', 'containers sealed', 12, 2, 300],
  eng:['engine tested', 'engines tested', 13, 4, 1200], abel:['Abel bulldozer', 'Abel bulldozers', 13, 1, 8000], dun:['Dunmore lorry', 'Dunmore lorries', 13, 2, 5000], tarn:['Tarn carrier', 'Tarn carriers', 14, 1, 15000], tom:['Big Tom crane', 'Big Tom cranes', 15, 1, 12000], iron:['Ironhill tank', 'Ironhill tanks', 15, 1, 60000],
  ma:['Mallory trainer', 'Mallory trainers', 16, 1, 150000], as:['Ashcombe helicopter', 'Ashcombe helicopters', 16, 1, 100000], ok:['lorry away on time', 'lorries away on time', 1, 3, 40] };
export const sayN = (k, n) => `${n} ${THINGS[k][n === 1 ? 0 : 1]}`;

/* ================================================================= the contract series */
export const PROJECTS = { roof:{ name:'The school roof', line:'It has leaked since the storm of 1977. Mr. Alder teaches under an umbrella.', done:'A new roof on Ashford Primary, and a bell that rings.' }, lamps:{ name:'Lamps for the bridge', line:'Two hundred people walk home over the Wend Bridge in the dark.', done:'Eight lamps on the Wend Bridge, lit at dusk.' },
  ward:{ name:'A wing for the hospital', line:'The doctor says: sleep, soup and a window to look out of. There is nowhere to give them that.', done:'The Ashford Wing is open: a quiet house where the valley gets its strength back.' }, band:{ name:'A bandstand for the green', line:'The town band has practised in the bus shelter for six years.', done:'The band has a roof over its brass.' } };
export const KINDS = {
  town:{ name:'Town project', icon:'star', line:'Built from what the works makes, and the town keeps it.', want:['crate', 'pipe', 'tool', 'valve', 'abel', 'ok'] },
  export:{ name:'Export run', icon:'truck', line:'A ship is waiting at the docks. She takes all we can box.', want:['box', 'valve', 'part', 'tool', 'pipe', 'ok'] },
  defence:{ name:'Defence batch', icon:'shield', line:'The National Defence Procurement Board, all on one sheet of paper.', want:['dun', 'tarn', 'iron', 'ma', 'eng', 'part'] },
  relief:{ name:'Relief rush', icon:'heart', line:'', want:['crate', 'pipe', 'abel', 'as', 'eng', 'ok'] },
  mastery:{ name:'Mastery challenge', icon:'medal', line:'For the plate by the door, and because we can.', want:['part', 'ok', 'eng', 'tom', 'iron', 'ma'] } };
const ORDER = ['town', 'export', 'defence', 'relief', 'mastery'], TROUBLE = [['Marrow Bridge is under water', 'The river took the lower town on Sunday night.'], ['Hard frost at Tollgate Moor', 'Two weeks of snow, and the pipes have burst in four streets.'], ['A landslip at Slatecombe', 'The road is gone, and the only way in is over the hill.']];
export const freshE = () => ({ no:0, s:null, done:0, built:{}, medal:{}, best:{}, rec:{ day:0, week:0, tank:0, run:0 }, run:0, rate:{}, ago:{}, wk:null, shows:{}, cups:{ county:0, air:0 }, last:null });

// what the works does in a day, learned from the days themselves: rate moves a third of the way to each new day
// ago: how many working days a thing has not been made: the average fades slowly, and still spoke of Tarns a week after their last contract
export function learn(E, day){ E.ago ||= {}; for (const k in THINGS) { const n = Math.max(0, day[k] || 0), r = E.rate[k]; E.ago[k] = n > 0 ? 0 : (E.ago[k] || 0) + 1; E.rate[k] = r === undefined ? n : Math.round((r + (n - r) / 3) * 100) / 100; } return E; }
const idle = (E, t) => (E.ago && E.ago[t]) || 0;
// a new series: three to five orders one after another, never more than what the works has shown it can do in four working days,
// and never a thing it has not made of late (a line that stands idle by the player's choice is not asked for)
export function offer(E, level, rnd = Math.random, kind = null){ const left = Object.keys(PROJECTS).filter(p => !E.built[p]); let k = kind || ORDER[E.no % ORDER.length]; if (k === 'town' && !left.length) k = 'export'; const K = KINDS[k];
  const can = K.want.filter(t => THINGS[t][2] <= level && idle(E, t) < 3 && (E.rate[t] || 0) * 1.3 >= THINGS[t][3] * .5).slice(), n = Math.min(5, 3 + Math.floor(rnd() * 3)), o = []; if (can.length < 3) for (const t of ['crate', 'pipe', 'tool', 'ok', 'valve']) if (!can.includes(t) && can.length < 3) can.push(t);
  const share = 3.6 / n; let pool = [...can]; for (let i = 0; i < n; i++) { if (!pool.length) pool = [...can]; const t = pool.splice(Math.floor(rnd() * pool.length), 1)[0], per = Math.max(E.rate[t] || 0, THINGS[t][3] * .7), raw = per * share * (.75 + rnd() * .35); o.push([t, nice(Math.max(THINGS[t][3], raw))]); }
  o.sort((a, b) => o.indexOf(a) - o.indexOf(b)); const s = { no:E.no + 1, k, o, at:0, from:null, p:k === 'town' ? left[Math.floor(rnd() * left.length)] : '', rep:k === 'relief' ? 5 : 4 }; if (k === 'relief') s.t = Math.floor(rnd() * TROUBLE.length); s.pay = reward(E, s); return s; }
const nice = n => n < 12 ? Math.round(n) : n < 60 ? Math.round(n / 2) * 2 : Math.round(n / 5) * 5;
// about a tenth of an average week, in whole hundred thousands: a thank you, not a wage
export const reward = (E, s) => Math.max(5e5, Math.round((E.rate.cash || 0) * 5 * (s.k === 'mastery' ? .08 : .11) / 1e5) * 1e5);
export const titleOf = s => s.k === 'town' ? PROJECTS[s.p].name : s.k === 'relief' ? TROUBLE[s.t || 0][0] : `${KINDS[s.k].name} number ${s.no}`, lineOf = s => s.k === 'town' ? PROJECTS[s.p].line : s.k === 'relief' ? TROUBLE[s.t || 0][1] : KINDS[s.k].line;
export function begin(E, s, C){ E.no = Math.max(E.no, s.no); E.s = s; s.at = 0; s.from = { ...pickC(s, C) }; return s; }
const pickC = (s, C) => Object.fromEntries(s.o.map(([t]) => [t, C[t] || 0]));
// how far the order that is open has got; C: everything counted since the works began
export const got = (s, C) => { const [t, n] = s.o[s.at] || []; return t ? Math.max(0, Math.min(n, (C[t] || 0) - (s.from[t] || 0))) : 0; };
// looks whether the open order is filled; hands back 'step', 'all' or ''
export function check(E, C){ const s = E.s; if (!s || s.at >= s.o.length) return ''; if (got(s, C) < s.o[s.at][1]) return ''; s.at++; s.from = { ...pickC(s, C) }; if (s.at < s.o.length) return 'step'; E.done++; if (s.k === 'town') E.built[s.p] = E.done; E.last = { no:s.no, k:s.k, t:titleOf(s) }; E.s = null; return 'all'; }

// a line has been stopped, or there is no contract for it: the open order is changed for something the works does make. It costs nothing, and keeps the share already done
// left(t): how many of a thing are still owed on a contract that is open; what is made for anybody has no end
const ANY = () => Infinity;
export function swap(E, C, level, rnd = Math.random, left = ANY){ const s = E.s; if (!s || !s.o[s.at]) return null; const [t, n] = s.o[s.at], k0 = got(s, C) / n, can = [...new Set([...KINDS[s.k].want, 'crate', 'pipe', 'ok'])].filter(q => q !== t && THINGS[q][2] <= level && (E.rate[q] || 0) > 0 && idle(E, q) < 2 && left(q) > 0).sort((a, b) => E.rate[b] / THINGS[b][3] - E.rate[a] / THINGS[a][3]).slice(0, 3), q = can.length ? can[Math.floor(rnd() * can.length)] : 'crate', m = nice(Math.max(THINGS[q][3] * .5, (E.rate[q] || THINGS[q][3]) * 3.6 / s.o.length * (1 - k0) * .9)); s.o[s.at] = [q, Math.max(1, Math.min(m, left(q)))]; s.from[q] = C[q] || 0; return s.o[s.at]; }
// an order comes up: never for more than the open contracts have left, and for something else if they have none
export function settle(E, C, level, rnd = Math.random, left = ANY){ const s = E.s, o = s && s.o[s.at]; if (!o) return ''; const n = left(o[0]); if (n >= o[1]) return ''; if (n >= o[1] / 2) { o[1] = Math.floor(n); return 'less'; } swap(E, C, level, rnd, left); return 'other'; }

/* ================================================================= factory excellence: five measures of a working week */
// up: more is better. g: bronze, silver, gold
export const MEDALS = { out:{ name:'Output', up:1, g:[900, 1300, 1700], say:v => `${Math.round(v)} goods a day`, tip:'Goods and machines made in a day and its night, on the week\'s average' }, qual:{ name:'Quality', up:1, g:[85, 92, 97], say:v => `${v.toFixed(0)}% right first time`, tip:'Parts that pass the lab the first time' },
  power:{ name:'Power', up:0, g:[14, 11, 8.5], say:v => `${v.toFixed(0)} kWh a hundred goods`, tip:'The power it takes to make a hundred goods' }, up:{ name:'Uptime', up:1, g:[80, 90, 96], say:v => `${v.toFixed(0)}% of the day`, tip:'Working time without a single machine stopped by a fault' }, time:{ name:'On time', up:1, g:[85, 94, 100], say:v => `${v.toFixed(0)}% of lorries`, tip:'Lorries that left before their hour' } };
export const TIER = ['', 'Bronze', 'Silver', 'Gold'], TIER_COL = ['#5b5f63', '#b0733c', '#b9c0c6', '#e0b13e'];
export const tierOf = (k, v) => { const M = MEDALS[k]; if (v === null || v === undefined || !isFinite(v)) return 0; return M.g.filter(g => M.up ? v >= g : v <= g).length; };
// a week closed: every measure's medal, and the best it has ever been
export function closeWeek(E, w){ const out = {}; for (const k in MEDALS) { const t = tierOf(k, w[k]); out[k] = { v:w[k] ?? null, t }; if (t > (E.best[k] || 0)) { E.best[k] = t; out[k].best = 1; } } E.medal = out; return out; }
export const goldAll = E => Object.keys(MEDALS).every(k => (E.best[k] || 0) >= 3);

/* ================================================================= the works' own records */
export const RECORDS = { day:{ name:'Best day', say:(v, f) => f(v) }, week:{ name:'Best week', say:(v, f) => f(v) }, tank:{ name:'Fastest tank round the course', say:v => `${v.toFixed(1)} s`, low:1 }, run:{ name:'Longest run without a fault', say:v => v < 10 ? `${v.toFixed(1)} hours` : `${(v / 10).toFixed(1)} working days` } };
export function record(E, k, v){ if (!(v > 0)) return false; const R = E.rec, was = R[k] || 0, better = RECORDS[k].low ? !was || v < was - .05 : v > was * 1.0001; if (!better) return false; R[k] = Math.round(v * 100) / 100; return !!was; }

/* ================================================================= the legacy collection, in the glass cases of the lobby */
export const LEGACY = [
  { id:'crate', name:'Grandad\'s first crate machine', line:'1931. It still runs. Do not ask it to hurry.', got:() => true }, { id:'clock', name:'Gus\'s brass clock', line:'Forty years on the gatehouse wall, four minutes slow for all of them.', got:c => !c.clockGiven }, { id:'beam', name:'The first beam', line:'Cast in our own furnace. A little crooked, and nobody minds.', got:c => c.level >= 8 },
  { id:'ribbon', name:'Two ends of a ribbon', line:'From the Wend Bridge, 6 March 1978.', got:c => c.level >= 13 }, { id:'gradea', name:'The first Grade A stamp', line:'Dr. Voss does not give these away.', got:c => c.gradeA > 0 }, { id:'link', name:'A link of the first Ironhill\'s track', line:'Eleven kilograms. Mind your toes.', got:c => c.irons > 0 },
  { id:'model', name:'The first Mallory, one to ten', line:'Made in the apprentices\' own time, down to the seat belts.', got:c => c.mallorys > 0 }, { id:'flag', name:'The flag she flew under', line:'Dropped once, on a Wednesday, by you.', got:c => c.flag > 0 },
  { id:'cupc', name:'The County Show cup', line:'For the best stand on the green.', got:c => c.county > 0 }, { id:'cupa', name:'The Air Show plate', line:'Three Mallorys, one line, not a hair between them.', got:c => c.air > 0 }, { id:'town', name:'The freedom of the town', line:'For four gifts, built out of our own goods.', got:c => c.projects >= 4 }, { id:'gold', name:'Five gold medals', line:'Output, quality, power, uptime, on time. All of them, once.', got:c => !!c.goldAll }, { id:'papers', name:'Sixteen papers by Prof. Aldous', line:'Bound in green. One of them has a tea ring.', got:c => c.papers >= 16 } ];

/* ================================================================= the names and the colours */
export const NAMES = ['Iron Valley Corporation', 'Ashford Iron Valley Corporation', 'Valley Iron & Engineering', 'Ashford Industries International'];
export const LIVERY = { olive:['Works Olive & Cream', '#4c5637', '#efe6cc'], green:['Ashford Green & Brass', '#1f4a37', '#c9a24a'], blue:['Valley Blue & White', '#24507c', '#f2f2ec'], red:['Furnace Red & Black', '#a02a22', '#26262a'], yellow:['Signal Yellow & Grey', '#d9a520', '#5b6066'], maroon:['Heritage Maroon & Gold', '#6b1f2b', '#d8b04a'], show:['Air Show White & Red', '#f4f1e8', '#c2272d', 'air'], fair:['County Show Green & White', '#3c7a3f', '#f4f1e8', 'county'] };

/* ================================================================= the show weekends: the real calendar's, turn and turn about */
export const weekNo = d => { const t = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate())); return Math.floor((t.getTime() / 864e5 + 3) / 7); };   // counted from a Monday, so that Saturday and Sunday share a number
export const showOn = d => { const w = d.getDay(); return w === 6 || w === 0 ? { k:weekNo(d) % 2 ? 'air' : 'county', key:'w' + weekNo(d) } : null; };
export const SHOWS = { county:{ name:'The County Show', line:'Jam, tractors, brass bands and one very large marrow.', win:'fair' }, air:{ name:'The Ashcombe Air Show', line:'Three Mallorys over the town square at two o\'clock.', win:'show' } };
// one show a weekend; fog or a gale puts it off to the next working day in the game
export const showDue = (E, d, badSky) => { const s = showOn(d); return s && !E.shows[s.key] ? { ...s, wait:!!badSky } : null; };
export function showDone(E, s){ const was = E.cups[s.k] || 0; E.shows[s.key] = 1; const keys = Object.keys(E.shows); while (keys.length > 6) delete E.shows[keys.shift()]; E.cups[s.k] = was + 1; return was === 0; }

/* ================================================================= a save from anywhere comes back whole */
export function mendE(E){ const f = freshE(); for (const k in f) if (E[k] === undefined || (E[k] === null && f[k] !== null)) E[k] = f[k]; for (const k in f.rec) if (!isFinite(E.rec[k])) E.rec[k] = 0; for (const k in f.cups) if (!isFinite(E.cups[k])) E.cups[k] = 0; for (const k in E.rate) if (!isFinite(E.rate[k]) || E.rate[k] < 0) delete E.rate[k]; for (const k in E.ago) if (!isFinite(E.ago[k]) || E.ago[k] < 0) delete E.ago[k];
  const s = E.s; if (s && (!KINDS[s.k] || !Array.isArray(s.o) || !s.o.length || s.o.some(q => !THINGS[q[0]] || !(q[1] > 0)) || !s.from || (s.k === 'town' && !PROJECTS[s.p]))) E.s = null; else if (s) { s.at = Math.max(0, Math.min(s.o.length - 1, Math.floor(s.at) || 0)); if (!(s.pay > 0)) s.pay = 5e5; } return E; }
