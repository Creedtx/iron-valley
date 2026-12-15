"""Gait cycles for the HD people (build 0.54): a walk and a run worked out frame by frame. Build 0.55: the walk
slowed to an ordinary 1.4 m/s at 112 steps a minute, the run replaced by a brisk walk (1.95 m/s): nobody in the
yard runs. Both tuned to the same gait data: the stance knee nearly straight at mid-stance, about 40 degrees at
toe-off and 65 in the swing, the thigh from about -15 to +32 degrees, the hips rising and falling about 5 cm.

The 0.53 walk was eight poses, keyed on uneven frames and sampled at 15 a second, with the hips' height set only
on those eight poses: the legs moved in visible steps, and the owner, who moves at 3.4 m/s at full stick, had
nothing but that walk played 1.4 times too fast. Here each cycle is a smooth periodic curve through measured
joint angles (hip and knee flexion, and the foot's own pitch to the ground, after the normal adult gait data in
Winter, The Biomechanics and Motor Control of Human Gait, and Novacheck, The biomechanics of running), keyed on
every frame, and three things are solved on every frame rather than guessed:

  - the hips' height: the foot in stance (its lowest point, heel or toe) touches the floor and never goes
    through it; in a run's flight both feet are off it and the hips follow a smooth arc;
  - the hips' small surge forward and back, so the foot in stance stays planted while the body moves on at a
    steady speed (in double support both feet share it);
  - the speed the cycle covers at its own rate (V), which the game reads to turn the legs at the pace a person
    moves (game/game.js HD_GAIT).

Plain Python, no bpy: `python3 blender/assets/gait_hd.py` prints both cycles' numbers.
"""
import math

D = math.radians
# the rig's legs at rest, seen from the side (forward, up): the thigh from the hip joint to the knee, the shin from the
# knee to the ankle (people_hd BONES). At rest the knee is a little forward of the line and the ankle 2.6 cm behind
# it: the rig's angles are turns from these, so a straight leg is the rest plus a little.
THIGH_V, SHIN_V = (0.006, -0.42), (-0.026, -0.417)
L_THIGH, L_SHIN = math.hypot(*THIGH_V), math.hypot(*SHIN_V)
T0, S0 = math.degrees(math.atan2(THIGH_V[0], -THIGH_V[1])), math.degrees(math.atan2(SHIN_V[0], -SHIN_V[1]))
HIP_H = 0.925
ANKLE_H = HIP_H + THIGH_V[1] + SHIN_V[1]
HIP_J = (0.092, 0.0, -0.025)    # a hip joint from the hips bone's head (left; x left, y back, z up), about which the hips turn


def hip_joint(sx, roll, yaw):
    """a hip joint's shift (forward, up) when the hips roll and turn (radians, about the armature's back and up axes;
    turned first, then rolled, as the rig does): sx +1 left, -1 right"""
    x, y, z = sx * HIP_J[0], HIP_J[1], HIP_J[2]
    x, y = x * math.cos(yaw) - y * math.sin(yaw), x * math.sin(yaw) + y * math.cos(yaw)
    x, z = x * math.cos(roll) + z * math.sin(roll), -x * math.sin(roll) + z * math.cos(roll)
    return -(y - HIP_J[1]), z - HIP_J[2]


def hips_turn(spec, ph):
    """the hips' roll (the side over the stance leg up) and turn (with the leg swinging forward) at phase ph"""
    return -spec["roll"] * math.sin(math.tau * ph), -spec["yaw"] * math.cos(math.tau * ph)
FPS = 30
# the boot's sole seen from the side, from the ankle (forward, up): the back of the heel, its corner, the flat of
# the sole, the ball, the toe spring and the toe. Measured on the HD boot; people_hd measures it again on the mesh
# it builds and hands it in (set_sole), so the walk always rolls on the boot it is drawn with.
SOLE = [(-0.062, -0.0712), (-0.062, -0.0831), (-0.061, -0.0872), (-0.059, -0.0882), (0.122, -0.0882),
        (0.211, -0.0869), (0.237, -0.0857), (0.249, -0.0823), (0.25, -0.073)]
_H = _TH = _X = None


def set_sole(pts):
    """the lower outline of the sole (any points of it, from the ankle: forward, up): kept as its lower convex hull,
    the edges' slopes, and where each corner of it comes down on the floor as the foot rolls over it without
    slipping (a flat foot puts the flat of the sole at its own place)"""
    global _H, _TH, _X, SOLE
    pts = sorted(set((round(f, 4), round(u, 4)) for f, u in pts))
    H = []
    for q in pts:
        while len(H) >= 2 and ((H[-1][0] - H[-2][0]) * (q[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (q[0] - H[-2][0])) <= 0:
            H.pop()
        H.append(q)
    TH = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(H, H[1:])]
    k = min(range(len(TH)), key=lambda i: abs(TH[i]))            # the flat of the sole
    X = [0.0] * len(H)
    X[k] = H[k][0]
    for i in range(k + 1, len(H)):
        X[i] = X[i - 1] + math.dist(H[i], H[i - 1])
    for i in range(k - 1, -1, -1):
        X[i] = X[i + 1] - math.dist(H[i], H[i + 1])
    SOLE, _H, _TH, _X = [tuple(q) for q in H], H, TH, X


set_sole(SOLE)


def pspline(pts):
    """periodic cubic spline (period 1) through [(phase, value)]: smooth through every point, no seam"""
    pts = sorted(pts)
    n = len(pts)
    x = [p[0] for p in pts]
    y = [p[1] for p in pts]
    h = [((x[(i + 1) % n] - x[i]) % 1.0) or 1.0 for i in range(n)]
    A = [[0.0] * n for _ in range(n)]
    b = [0.0] * n
    for i in range(n):
        hp, hi = h[i - 1], h[i]
        A[i][(i - 1) % n] += hp
        A[i][i] += 2 * (hp + hi)
        A[i][(i + 1) % n] += hi
        b[i] = 6 * ((y[(i + 1) % n] - y[i]) / hi - (y[i] - y[i - 1]) / hp)
    for c in range(n):                                   # Gaussian elimination with partial pivoting
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[p], b[c], b[p] = A[p], A[c], b[p], b[c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            for k in range(c, n):
                A[r][k] -= f * A[c][k]
            b[r] -= f * b[c]
    M = [0.0] * n
    for r in range(n - 1, -1, -1):
        M[r] = (b[r] - sum(A[r][k] * M[k] for k in range(r + 1, n))) / A[r][r]

    def f(ph):
        ph %= 1.0
        i = n - 1
        for k in range(n):
            if x[k] <= ph:
                i = k
        t = (ph - x[i]) % 1.0
        hi, j = h[i], (i + 1) % n
        a = (hi - t) / hi
        bb = t / hi
        return a * y[i] + bb * y[j] + ((a ** 3 - a) * M[i] + (bb ** 3 - bb) * M[j]) * hi * hi / 6
    return f


def leg_points(hip, knee, pitch):
    """the sole's outline (x forward, z up) from the hip joint, sagittal plane; degrees: hip flexion, knee flexion,
    the foot's pitch to the floor (toes up +). The ankle angle the rig needs is pitch - shin angle."""
    a1, a2, g = D(T0 + hip), D(S0 + hip - knee), D(pitch)
    kx, kz = L_THIGH * math.sin(a1), -L_THIGH * math.cos(a1)
    ax, az = kx + L_SHIN * math.sin(a2), kz - L_SHIN * math.cos(a2)
    return [(ax + f * math.cos(g) - u * math.sin(g), az + f * math.sin(g) + u * math.cos(g)) for f, u in _H]


def _rot(g, f, u):
    return f * math.cos(g) - u * math.sin(g), f * math.sin(g) + u * math.cos(g)


def ankle_at(P, g):
    """the ankle (x, z) of a foot at pitch g (radians, toes up +) rolling on the floor: P is where its ankle is with
    the foot flat. The corner of the sole on the floor is the one both of whose edges are off it; the foot turns
    about it, and the next corner comes down where the edge between them lies, so the sole never slides."""
    i = len(_H) - 1
    for j, th in enumerate(_TH):
        if th + g > 0:
            i = j
            break
    dx, dz = _rot(g, *_H[i])
    return P + _X[i] - dx, -dz


def ik(hx, hz, ax, az):
    """the rig's hip and knee angles (degrees, turns from the rest pose) putting the ankle at (ax, az) from a hip
    joint at (hx, hz); the knee bends forward. Returns also how much the leg is short of reaching (0 when it reaches)
    and the knee's real bend (between thigh and shin)."""
    dx, dz = ax - hx, az - hz
    d = math.hypot(dx, dz)
    short = max(0.0, d - (L_THIGH + L_SHIN) * 0.9995)
    d = min(d, (L_THIGH + L_SHIN) * 0.9995)
    phi = math.atan2(dx, -dz)
    kin = math.acos(max(-1.0, min(1.0, (L_THIGH ** 2 + L_SHIN ** 2 - d * d) / (2 * L_THIGH * L_SHIN))))
    al = math.acos(max(-1.0, min(1.0, (L_THIGH ** 2 + d * d - L_SHIN ** 2) / (2 * L_THIGH * d))))
    a = math.degrees(phi + al)                  # the thigh's angle from straight down, forward +
    bend = math.degrees(math.pi - kin)
    hip = a - T0
    return hip, hip - (a - bend - S0), short, bend


def _lift(s, a, b):
    """the swing foot's pick-up over the swing (0 to 1, 1 at its highest): rising at slope a as the toe leaves,
    coming down at slope b onto the heel; a cubic s (1 - s)(a + (b - a) s), scaled to peak at 1"""
    def f(t):
        return t * (1 - t) * (a + (b - a) * t)
    pk = max(f(i / 200) for i in range(201))
    return f(s) / pk


def _herm(p0, p1, m0, m1, s):
    s2, s3 = s * s, s * s * s
    return (2 * s3 - 3 * s2 + 1) * p0 + (s3 - 2 * s2 + s) * m0 + (-2 * s3 + 3 * s2) * p1 + (s3 - s2) * m1


# phase from the left foot's strike; the right leg is the same half a cycle later. pitch: the foot's own angle
# to the floor (degrees, toes up +): on the heel after the strike, flat, then rolling over the toe to push off
WALK = dict(
    V=1.4,              # build 0.55: an ordinary walk about the yard (m/s), what the crew and the owner mostly do
    frames=32,          # 1.067 s a stride (1.49 m): 112 steps a minute, the cadence of a person walking at 1.4 m/s
    stance=0.62,        # toe-off at 62%: double support 0-12% and 50-62%
    bob=0.026,          # the hips rise over the stance leg and drop in double support, twice a stride (about 5 cm in all)
    peak=0.28,          # ...highest at 28% (and 78%) of the stride, over the middle of single support
    mid=0.38,           # the foot passes under the hip 38% of the way through its stance
    knee_min=5.0,       # the stance knee never locks quite straight
    lift=0.03,           # the swing foot is picked up this much above a plain swing
    lift_k=(1.5, 1.0),  # ...rising quickly as the toe leaves, highest early in the swing, the heel let down gently
    tan_k=(1.0, 0.6),   # the swing leaves at the toe's own speed (none) and lands still on the floor
    roll=0.04,          # the hips roll up over the stance leg (radians)...
    yaw=0.06,           # ...and turn with the leg swinging forward; the legs are solved from where these put the hips' joints
    pitch=[(0, 18), (5, 8), (10, 0), (22, 0), (34, 0), (42, -4), (50, -14), (56, -28), (62, -50), (70, -36),
           (80, -12), (90, 6), (96, 15)],
)
BRISK = dict(
    V=1.95,             # a brisk walk, somebody in a hurry who is still walking (the 0.54 run, 3.4 m/s, is gone)
    frames=26,          # 0.867 s a stride (1.69 m): 138 steps a minute
    stance=15 / 26,     # toe-off at 58%, on a frame (a toe-off between two keys slides the toe): always a foot down
    bob=0.028,
    peak=0.28,
    mid=0.38,
    knee_min=4.0,
    lift=0.04,
    lift_k=(1.5, 1.0),
    tan_k=(1.0, 0.6),
    roll=0.035,
    yaw=0.075,          # the hips turn more with the longer stride
    pitch=[(0, 20), (4.8, 9), (9.6, 0), (19.2, 0), (28.8, 0), (36.5, -5), (44.2, -16), (51, -30), (57.7, -48),
           (66.2, -38), (76.7, -12), (87.3, 8), (94.7, 18)],
)


def cycle(spec):
    """every frame of one stride, the feet planted while they carry the body: leg angles for the rig (hip, knee,
    ankle) for both legs and the hips' drop (dz). The hip joint moves on at V; each foot strikes at its place,
    rolls heel to toe on the spot, then swings to its next place a stride on."""
    N, V, S = spec["frames"], spec["V"], spec["stance"]
    T = N / FPS
    stride = V * T
    pf = pspline([(p / 100, v) for p, v in spec["pitch"]])
    run = S < 0.5
    g0 = D(pf(0.0))
    hx0 = 0.0

    def pivot(x):                    # a foot is placed by where its ankle stands with the foot flat
        return x

    # where the left heel strikes, relative to the hip joint at that moment: chosen so the stance is centred
    # under the body (the foot passes under the hip at mid-stance, a little later in a walk)
    def foot_path(q, xs):
        """the ankle (world x, z) of a foot whose heel struck at xs at phase 0 of its own cycle, at phase q"""
        if q < S:
            return ankle_at(pivot(xs), D(pf(q)))
        # the swing, worked out relative to the hip joint (which moves on at V): from where the toe left to where
        # the heel comes down, leaving and arriving with a share (tan_k) of the speeds the stance has there, so the
        # foot does not reach out past its landing and come back, and picked up `lift` on the way
        tq0, tq1 = S * T, T
        a0 = ankle_at(pivot(xs), D(pf(S)))
        a1 = ankle_at(pivot(xs + stride), D(pf(1.0)))
        r0 = (a0[0] - V * tq0, a0[1])
        r1 = (a1[0] - V * tq1, a1[1])
        e = 1e-3
        b0 = ankle_at(pivot(xs), D(pf(S - e)))
        b1 = ankle_at(pivot(xs + stride), D(pf(e)))
        sw = (1 - S) * T
        k0, k1 = spec["tan_k"]
        v0 = [(a0[0] - b0[0]) / (e * T) - V, (a0[1] - b0[1]) / (e * T)]
        v1 = [(b1[0] - a1[0]) / (e * T) - V, (b1[1] - a1[1]) / (e * T)]
        s = (q - S) / (1 - S)
        x = _herm(r0[0], r1[0], k0 * v0[0] * sw, k1 * v1[0] * sw, s) + V * (S + s * (1 - S)) * T
        z = _herm(r0[1], r1[1], k0 * v0[1] * sw, k1 * v1[1] * sw, s) + spec["lift"] * _lift(s, *spec["lift_k"])
        return x, z

    def hips_z(ph, h0):
        if run:
            return h0 - spec["bob"] * math.cos(TAU2 * (ph - S / 2))
        return h0 + spec["bob"] * math.cos(TAU2 * (ph - spec.get("peak", S / 2)))   # highest over the stance leg, lowest in double support

    # the heel strikes ahead of the hip joint by `reach`: found so the stance is centred (the foot is under the
    # hip half way through its stance)
    def place(ph_mid):
        best = None
        for i in range(-160, 161):
            r = i / 200
            ax, _ = ankle_at(pivot(r), D(pf(ph_mid)))
            err = abs(ax - V * ph_mid * T)
            if best is None or err < best[0]:
                best = (err, r)
        return best[1]
    reach = place(S * spec.get("mid", 0.5 if run else 0.45))

    def solve(h0):
        rows, worst, why = [], 0.0, None
        for f in range(N):
            ph = f / N
            hx0, hz0 = V * ph * T, HIP_H + hips_z(ph, h0)
            row = {"ph": ph, "dz": hz0 - HIP_H}
            roll, yaw = hips_turn(spec, ph)
            for side, off in (("L", 0.0), ("R", 0.5)):
                jx, jz = hip_joint(1 if side == "L" else -1, roll, yaw)
                hx, hz = hx0 + jx, hz0 + jz
                q = (ph - off) % 1.0
                # the strike this foot is on, or swinging from: L struck at 0; R at T/2, or the one before it
                xs = reach if side == "L" else reach + (stride / 2 if ph >= 0.5 else -stride / 2)
                ax, az = foot_path(q, xs)
                hip, knee, short, bend = ik(hx, hz, ax, az)
                g = D(pf(q))
                row[side] = dict(hip=hip, knee=knee, bend=bend, ankle=math.degrees(g) - (hip - knee), stance=q < S, ax=ax - hx, az=az)
                bad = max(short, max(0.0, spec["knee_min"] - bend) / 400 if q < S else 0.0)
                if bad > worst:
                    worst, why = bad, (f, side, "stance" if q < S else "swing", round(short, 4), round(bend, 1))
            rows.append(row)
        return rows, worst, why
    lo, hi = -0.3, 0.1
    for _ in range(40):                  # the highest hips at which every stance knee keeps its bend
        mid = (lo + hi) / 2
        if solve(mid)[1] > 0:
            hi = mid
        else:
            lo = mid
    rows, _, _ = solve(lo)
    cycle.why = solve(lo + 0.002)[2]      # what holds the hips down (frame, leg, stance or swing)
    return rows, V, T


TAU2 = 2 * math.tau


def check(rows, V, T, spec, sub=8):
    """the sole against the floor, from the solved angles as the game plays them (each joint's angle eased from
    one key to the next): how fast a point of the sole on the floor slides (slip), how fast one skims along within
    3 mm of it (scuff: moving over 0.3 m/s and not coming down onto it), how far it sinks, the swing's clearance,
    the hips' range"""
    N = len(rows)
    dt = T / N / sub
    slip = scuff = 0.0
    sink, clear = 0.0, 9.0
    prev = None

    def mix(a, b, t):
        return {k: a[k] + (b[k] - a[k]) * t for k in ("hip", "knee", "ankle")}
    for f in range(N):
        a, b = rows[f], rows[(f + 1) % N]
        for j in range(sub):
            t = j / sub
            hx0, hz0 = V * (f + t) * T / N, HIP_H + a["dz"] + (b["dz"] - a["dz"]) * t
            roll, yaw = hips_turn(spec, (f + t) / N)
            cur = {}
            for sd in "LR":
                jx, jz = hip_joint(1 if sd == "L" else -1, roll, yaw)
                hx, hz = hx0 + jx, hz0 + jz
                m = mix(a[sd], b[sd], t)
                pitch = m["ankle"] + m["hip"] - m["knee"]
                cur[sd] = [(hx + x, hz + z) for x, z in leg_points(m["hip"], m["knee"], pitch)]
                zl = min(p[1] for p in cur[sd])
                sink = min(sink, zl)
                if not a[sd]["stance"] and not b[sd]["stance"] and not rows[f - 1][sd]["stance"]:
                    clear = min(clear, zl)
                if prev:
                    for pa, pb in zip(prev[sd], cur[sd]):
                        v, w = abs(pb[0] - pa[0]) / dt, abs(pb[1] - pa[1]) / dt
                        if pa[1] < 0.0015 and pb[1] < 0.0015:
                            slip = max(slip, v)
                        if pa[1] < 0.003 and pb[1] < 0.003 and v > 0.3 and w < v / 4:
                            scuff = max(scuff, v)
            prev = cur
    return dict(slip=round(slip, 3), scuff=round(scuff, 2), sink=round(sink, 4), clear=round(clear, 3),
                dz=(round(min(r["dz"] for r in rows), 3), round(max(r["dz"] for r in rows), 3)),
                knee=[round(max(r[s]["bend"] for r in rows), 1) for s in "L"],
                hip=(round(min(r["L"]["hip"] for r in rows), 1), round(max(r["L"]["hip"] for r in rows), 1)))


if __name__ == "__main__":
    for name, spec in (("walk", WALK), ("brisk", BRISK)):
        rows, V, T = cycle(spec)
        print(f"{name}: V {V:.3f} m/s, stride {V * T:.2f} m in {T:.3f} s", check(rows, V, T, spec), "held by", cycle.why)
        for r in rows[::2]:
            print("   ", f"{r['ph']:.2f}", " ".join(f"{s}:{r[s]['hip']:6.1f}{r[s]['knee']:6.1f}{r[s]['ankle']:6.1f}{'*' if r[s]['stance'] else ' '}" for s in "LR"), f"dz {r['dz']:+.3f}")
