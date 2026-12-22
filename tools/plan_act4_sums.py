# Act IV: can each charter be finished in its six days? A second-by-second run of the material flow only (no walking, no faults).
# Rates for Levels 1-12 are the ones measured in the released game's own pacing run (parts: 49 a working day with every lathe upgrade).
#   python3 tools/plan_act4_sums.py
DAY = 570   # working seconds in a day after dinner
NAMES = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'second Mon']
def clock(t): return 'too late: after the second Monday' if t >= 6 * DAY else f"{NAMES[t // DAY]} {7 + (t % DAY + (30 if t % DAY >= 300 else 0)) // 60:02d}:{(t % DAY + (30 if t % DAY >= 300 else 0)) % 60:02d}"
def tested(what, times, need, opens, trip, back, test, batch=1, carriers=1):   # built units go to their test: carried there one by one (trip out, back home), tested one batch at a time
    free = [0] * carriers; course = 0; got = []; t0 = opens[0] * DAY + opens[1]
    for i in range(0, need, batch):
        if i + batch > len(times): print(f'  {what:34s} NOT DONE: only {len(times)} built'); return
        c = min(range(carriers), key=lambda k: free[k]); go = max(times[i + batch - 1], free[c], t0); free[c] = go + trip + back; course = max(go + trip, course) + test; got.append(course)
    print(f'  {what:34s} done {clock(got[-1])}, the first {clock(got[0])}')
def run(cfg):
    st = dict(cfg['start']); far = dict(cfg.get('far', {})); made = {}; times = {}; busy = {k: 0 for k in cfg['mach']}; job = {}; lorry = None; loads = 0; done = {}; idle = {k: {} for k in cfg['mach']}
    for t in range(cfg['days'] * DAY):
        day, s = divmod(t, DAY)
        for k, (sec, share) in cfg['feed'].items(): st[k] = st.get(k, 0) + share / sec
        cap = cfg['shuttle']['cap'][min(day, len(cfg['shuttle']['cap']) - 1)]   # the shuttle: loaded, over, unloaded, back
        if lorry is None:
            want = {k: max(0, n - far.get(k, 0)) for k, n in cfg['shuttle']['keep'].items()}; load = {}; room = cap
            for k in sorted(want, key=lambda k: far.get(k, 0) / cfg['shuttle']['keep'][k]):
                n = min(room, int(st.get(k, 0)), int(want[k])); room -= n
                if n: load[k] = n; st[k] -= n
            if load: n = sum(load.values()); lorry = [t + n * .8 + cfg['shuttle']['way'] + n * .8, load]
        elif t >= lorry[0] and lorry[1] is not None:
            for k, n in lorry[1].items(): far[k] = far.get(k, 0) + n; loads += n
            lorry = [t + cfg['shuttle']['way'], None]
        elif lorry[1] is None and t >= lorry[0]: lorry = None
        for m, M in cfg['mach'].items():
            if m in job:
                busy[m] += 1; job[m][0] -= 1
                if job[m][0] <= 0:
                    for k, n in job.pop(m)[1].items(): far[k] = far.get(k, 0) + n; made[k] = made.get(k, 0) + n; times.setdefault(k, []).append(t)
                continue
            why = 'not open'
            for r in M:   # recipes in order of need
                if t < r['from'][0] * DAY + r['from'][1] or made.get(next(iter(r['out'])), 0) >= r.get('max', 1e9): continue
                short = [k for k, n in r['in'].items() if far.get(k, 0) < n]
                if short: why = short[0]; continue
                for k, n in r['in'].items(): far[k] -= n
                job[m] = [r['t'] / r['k'][min(day, len(r['k']) - 1)], r['out']]; why = ''; break
            if why: idle[m][why] = idle[m].get(why, 0) + 1
        for name, need, get in cfg['charter']:
            if name not in done and get(made, loads) >= need: done[name] = t
    print(f"\n{cfg['name']}")
    for name, need, get in cfg['charter']: print(f"  {name:34s} {'done ' + clock(done[name]) if name in done else 'NOT DONE: ' + str(get(made, loads)) + ' of ' + str(need)}")
    for m in cfg['mach']: w = sorted(idle[m].items(), key=lambda q: -q[1])[:2]; print(f"    {m}: working {100 * busy[m] / cfg['days'] / DAY:.0f}% of the week; waited for {', '.join(f'{k} {v}s' for k, v in w) or 'nothing'}")
    print(f"    shuttle carried {loads}"); return times
U = lambda *steps: [1.2 ** n for n in steps]
G = lambda k: (lambda made, loads: made.get(k, 0))
def level13(name, eng_from, eng, parts_s, cap, tank=None):
    keep = {'parts': 40, 'valves': 20, 'beams': 28, 'pipes': 24}
    T = run(dict(name=name, days=6, start={'parts': 24, 'valves': 24, 'beams': 30, 'pipes': 60}, feed={'parts': (parts_s, .8), 'valves': (8.7, .5), 'beams': (6.9, .5), 'pipes': (4, .3)}, shuttle={'cap': cap, 'way': 20, 'keep': keep},
        mach={'engine line': [{'in': {'valves': 2, 'parts': 4}, 'out': {'engine': 1}, 't': 45, 'k': eng, 'from': eng_from}],
              'heavy press': [{'in': {'beams': 4}, 'out': {'frame': 1}, 't': 30, 'k': [1], 'from': (2, 120), 'max': 14}],
              'vehicle hall': [{'in': {'engine': 1, 'beams': 3, 'pipes': 6}, 'out': {'dunmore': 1}, 't': 60, 'k': [1], 'from': (4, 60), 'max': 12}, {'in': {'engine': 1, 'frame': 1}, 'out': {'abel': 1}, 't': 60, 'k': [1], 'from': (2, 150), 'max': 14}]},
        charter=[('60 engines built', 60, G('engine')), ('10 Abels', 10, G('abel')), ('10 Dunmores', 10, G('dunmore')), ('500 shuttle loads', 500, lambda m, l: l)]))
    tested('10 Dunmores tested on the track', T.get('dunmore', []), 10, (4, 60), 0, 0, 40); return T
def level14(name, hall, weld, tarn_from, plate_from=(2, 60), weld_from=(3, 60)):
    T = run(dict(name=name, days=6, start={'parts': 40, 'valves': 30, 'beams': 40, 'pipes': 60}, far={'engine': 4, 'parts': 20, 'valves': 10, 'beams': 20, 'pipes': 24}, feed={'parts': (8, .8), 'valves': (8.7, .5), 'beams': (6.9, .7), 'pipes': (4, .3)}, shuttle={'cap': [24], 'way': 20, 'keep': {'parts': 40, 'valves': 16, 'beams': 36, 'pipes': 20}},
        mach={'engine line': [{'in': {'valves': 2, 'parts': 4}, 'out': {'engine': 1}, 't': 45, 'k': U(3), 'from': (0, 0), 'max': 40}], 'plate mill': [{'in': {'beams': 1}, 'out': {'plate': 2}, 't': 8, 'k': U(0, 0, 0, 1, 1, 2), 'from': plate_from, 'max': 320}],
              'robot weld cell': [{'in': {'plate': 6}, 'out': {'hull': 1}, 't': 40, 'k': weld, 'from': weld_from, 'max': 24}],
              'vehicle hall': [{'in': {'hull': 1, 'engine': 1, 'parts': 4}, 'out': {'tarn': 1}, 't': 60, 'k': hall, 'from': tarn_from}, {'in': {'engine': 1, 'beams': 3, 'pipes': 6}, 'out': {'dunmore': 1}, 't': 60, 'k': hall, 'from': (0, 0), 'max': 10}]},
        charter=[('300 armour plates', 300, G('plate')), ('20 Tarns built', 20, G('tarn')), ('(10 more Dunmores)', 10, G('dunmore'))]))
    tested('20 Tarns over the ford, one by one', T.get('tarn', []), 20, (5, 30), 0, 0, 55); tested('20 Tarns over the ford, in fives', T.get('tarn', []), 20, (5, 30), 0, 0, 75, batch=5); return T
def level15(name, press, tank_from, tk, course=(4, 30), carriers=1):
    T = run(dict(name=name, days=6, start={'parts': 60, 'valves': 30, 'beams': 60, 'pipes': 60}, far={'engine': 6, 'parts': 30, 'valves': 16, 'beams': 30, 'pipes': 24, 'plate': 40}, feed={'parts': (8, .8), 'valves': (8.7, .5), 'beams': (6.9, .8), 'pipes': (4, .3)}, shuttle={'cap': [24, 32], 'way': 20, 'keep': {'parts': 48, 'valves': 16, 'beams': 60, 'pipes': 12}},
        mach={'engine line': [{'in': {'valves': 2, 'parts': 4}, 'out': {'engine': 1}, 't': 45, 'k': U(3), 'from': (0, 0), 'max': 44}], 'plate mill': [{'in': {'beams': 1}, 'out': {'plate': 2}, 't': 8, 'k': U(3), 'from': (0, 0), 'max': 260}],
              'robot weld cell': [{'in': {'plate': 8}, 'out': {'tank hull': 1}, 't': 60, 'k': U(2), 'from': (2, 0), 'max': 14}], 'track shop': [{'in': {'beams': 4, 'parts': 6}, 'out': {'tracks': 1}, 't': 40, 'k': [1], 'from': (2, 60), 'max': 14}], 'turret line': [{'in': {'plate': 4, 'parts': 2}, 'out': {'turret': 1}, 't': 45, 'k': [1], 'from': (2, 60), 'max': 14}],
              'vehicle hall': [{'in': {'engine': 1, 'beams': 6, 'parts': 2}, 'out': {'bigtom': 1}, 't': 75, 'k': [1], 'from': (1, 60), 'max': 16}], 'tank hall': [{'in': {'tank hull': 1, 'turret': 1, 'tracks': 1, 'engine': 2}, 'out': {'ironhill': 1}, 't': 120, 'k': tk, 'from': tank_from}]},
        charter=[('12 Big Toms (10 sold, 2 kept)', 12, G('bigtom')), ('10 Ironhills built', 10, G('ironhill'))]))
    tested('10 Ironhills round the course', T.get('ironhill', []), 10, course, 48, 42, 45, carriers=carriers); return T
if __name__ == '__main__':
    level13('LEVEL 13 as the Bible has it: engine line from Tuesday, no upgrades bought, lathe as at Level 12, shuttle 12', (1, 0), U(0), 11.6, [12])
    level13('LEVEL 13 proposed: engine line from Monday noon, upgrades one a day, two more lathe steps, shuttle 12 then 16, 20, 24', (0, 300), U(0, 1, 2, 3), 8.0, [12, 16, 20, 24])
    level14('LEVEL 14 as the Bible has it: first Tarn on Friday, no upgrades', U(0), U(0), (4, 60))
    level14('LEVEL 14 proposed: first Tarn on Thursday afternoon, weld and hall upgraded one step a day', U(0, 0, 0, 1, 2, 3), U(0, 0, 0, 1, 2, 3), (3, 300))
    level15('LEVEL 15 as the Bible has it: first Ironhill on Thursday morning, the course opens on Friday, one low-loader', None, (3, 60), U(0))
    level15('LEVEL 15 proposed: two hall steps, two low-loaders', None, (3, 60), U(0, 0, 0, 0, 1, 2), carriers=2)
    level15('LEVEL 15 proposed, and the course open for the works driver from Thursday afternoon', None, (3, 60), U(0, 0, 0, 0, 1, 2), course=(3, 330), carriers=2)
    print('\nLEVEL 16, one jig, at Bible speeds: a Mallory every', max(120, 60 + 0), 's of jig time and 14 precision parts; ten Mallorys (the Founder opens) =', 10 * 120 // 60, 'min of jig time and', 10 * 14, 'parts =', round(140 / 71, 1), 'days of the lathe')
