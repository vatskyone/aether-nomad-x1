"""Wear from repeated load: after how many landings the first small cracks are likely, and where.

A life of bush flying is written down as many small events: landings from soft to hard, bumps while rolling, brakes, turns, stones, gusts, manoeuvres, engine on and off.
Every event is a few moments in time. The forces of the frame, the wheel arms and the bolts are added up for each moment, because they grow in step with the load.
Every place then sees a swing in stress. Test curves tell how many swings of that size a weld, a bolt or a wooden beam takes. The used-up parts are added (Miner's rule).

Sources. Life curves for flight and ground loads, and the factor of 8 between a calculated middle life and the first inspection: US FAA, AC 23-13A.
Welded 4130 tube: NACA Technical Note 1262, series B, F and G. Tube corners, bolts and lugs: EN 1993-1-9, tables 8.1 and 8.7. Aluminium: AC 23-13A, figure A2-1.
Wood: Wood Handbook, table 5-17. Everything marked "own" is a guess that measurements have to replace.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from . import frame as f, joints as j, land as b2, tailwheel as tw, tough as t
from .core import G, KT

SAFE = 8.0                          # AC 23-13A, 2-26: a life from a calculation is divided by 8. There for aluminium with mean curves; for steel an engineer has to agree on the number
GOAL = 10_000                       # landings: about 30 years with 300 a year
MILES = 35.0                        # nautical miles between two landings: 20 minutes, own

# ---------------------------------------------------------------- how much a detail stands. Swing (range) in MPa, middle life in swings
KSI = 6.895
NACA = [(5.6, 387.9), (10.9, 81.1), (22.3, 34.5), (29.4, 13.5), (5.6, 562.7), (5.6, 195.5), (6.2, 105.0), (8.3, 211.3), (10.9, 102.8), (29.4, 7.4), (3.6, 971.6), (3.6, 385.2), (4.6, 455.8), (7.3, 226.3),
        (10.4, 70.3), (16.0, 32.1), (7.0, 212.4), (8.3, 183.8), (10.9, 64.9), (14.8, 36.3), (22.3, 17.1), (36.4, 3.6), (4.6, 330.7), (4.6, 230.1), (5.6, 447.8), (8.3, 243.8), (12.1, 89.5), (22.3, 13.0),
        (6.6, 169.0), (8.1, 134.4), (10.9, 154.0), (15.0, 42.5), (22.3, 27.7), (5.2, 780.9), (6.2, 219.6), (8.8, 249.8), (15.0, 56.4), (21.0, 13.8), (25.8, 20.8), (32.2, 9.7), (5.6, 250.4), (8.3, 99.9),
        (13.8, 20.4), (21.0, 17.8), (22.3, 18.1), (3.6, 170.4), (5.5, 96.6), (10.5, 31.6), (15.0, 51.0), (22.3, 21.0),
        (5.0, 3562.2), (10.0, 321.4), (15.0, 122.6), (20.0, 45.2), (24.5, 38.2), (30.0, 9.9), (5.0, 1906.2), (10.0, 128.2), (15.0, 53.9), (20.0, 25.7), (30.0, 6.6), (40.0, 1.8)]
# highest stress in ksi, turned from pull to push and back; thousands of turns until the 1 x 0.065 inch tube broke beside the weld


@lru_cache(None)
def tested() -> tuple:
    """Line through the tests: log10(N) = a - m log10(swing), and the scatter of log10(N)."""
    q = np.array(NACA)
    x, y = np.log10(2 * KSI * q[:, 0]), np.log10(1000 * q[:, 1])
    k, a = np.polyfit(x, y, 1)
    return -float(k), float(a), float((y - a - k * x).std(ddof=2))


THIN = 0.25                         # own: a wall thinner than the tested 1.65 mm stands less, because a small notch beside the weld takes a larger part of it
ON_TUBE = 2.0                       # the same report, series H: a tube welded on a tube instead of on a flat plate lived 1.6, 2.0 and 3.7 times as long. Only three tests
MIDDLE = 2.3                        # the EN curves are for 95 % survival; the middle life is about this much longer (scatter of log N 0.22, own)


def life(swing, kind, wall=1.65):
    """Middle number of swings to a crack one can find."""
    s = np.maximum(np.asarray(swing, float), 1e-3)
    if kind == "tube":                                                         # tested tube on plate. Below the stress for 2 million, a steeper line, because small swings hurt less
        m, a, _ = tested()
        s = s / np.minimum(1, np.asarray(wall) / 1.65) ** THIN
        knee = 10 ** ((a - math.log10(2e6)) / m)
        return np.where(s > knee, 10 ** (a - m * np.log10(s)), 2e6 * (knee / s) ** 5)
    if kind == "bolt":
        return MIDDLE * 2e6 * (100 / s) ** 5
    if kind == "aluminium":                                                    # figure A2-1 for a middle stress of 10 ksi: 19 ksi for 2,000, 1.9 ksi for 10 million swings
        return 1e7 * (2 * 1.9 * KSI / s) ** 3.7
    if kind == "wood":                                                         # share of the strength at the top of the swing: 0.4 for 30 million (finger joint), 1.0 for one, straight in between
        return 10 ** ((1 - np.minimum(s, 1)) / 0.6 * math.log10(3e7))
    c = dict(wall=45.0, lug=50.0, seam=100.0)[kind]
    knee = c * (2e6 / 5e6) ** (1 / 3)
    return MIDDLE * np.where(s > knee, 2e6 * (c / s) ** 3, 5e6 * (knee / s) ** 5)


# ---------------------------------------------------------------- unit loads. The frame answers in step with the load, so a few of them are enough
def _units() -> dict:
    out = {}
    side = lambda s: "right" if s > 0 else "left"
    xf, xr = f.FRONT_LUG[0] / 1000, f.REAR_LUG[0] / 1000
    x_at = lambda share: xf * share + xr * (1 - share)
    out["lift"] = lambda L: [L.wing((x_at(0.6), s * f.LIFT_Y, 2.25), (0, 0, f.M * G / 3)) for s in (1, -1)]          # two thirds of the weight, as in the landings of frame.py
    for s in (1, -1):
        for name, v in (("up", (1, 0, 0)), ("aft", (0, 1, 0)), ("out", (0, 0, 1))):
            out[f"{side(s)} {name}"] = lambda L, s=s, v=v: L.leg(s, *(q * f.LEG for q in v))
        for name, v in (("up", (1, 0)), ("aft", (0, 1))):
            out[f"{side(s)} axle {name}"] = lambda L, s=s, v=v: L.leg(s, v[0] * f.LEG, v[1] * f.LEG, 0, True)
    tail_up = lambda L, q, twist=0.0: L.shared([(6845.8, 0, 1702), f.on("U", 6490), f.left(f.on("U", 6490))], (6.70, 0, 1.70), (0, 0, q), (twist, 0, 0), "tailplane")
    def fly(L, share, forward):
        x, cg, xt = x_at(share), 2.24, 6.75
        tail = f.M * G * (cg - x) / (xt - x)
        for s in (1, -1):
            wing = (f.M * G - tail) / 2
            L.wing((x, s * f.LIFT_Y, 2.25), (-forward * wing, 0, wing))
        tail_up(L, tail)
    out["fly slow"] = lambda L: fly(L, 0.90, 0.20)                             # 1 G
    out["fly fast"] = lambda L: fly(L, 0.65, 0.0)
    out["roll"] = lambda L: [L.wing((x_at(0.75), s * f.LIFT_Y, 2.25), (0, 0, s * 0.125 * f.M * G)) for s in (1, -1)]      # a quarter of the weight more on one side than on the other
    nose = [f.on("L", 1118), f.left(f.on("L", 1118)), f.on("U", 1118), f.left(f.on("U", 1118))]
    out["engine"] = lambda L: L.shared(nose, (0.62, 0, 1.32), (-2800.0, 0, 0), (422.0, 0, 0), "engine and propeller")
    out["engine side"] = lambda L: L.shared(nose, (0.62, 0, 1.32), (0, 180 * G, 0), (0, 0, 0), "engine and propeller")
    h, v = 0.8 * f.Q_A * b2.S_H, 0.6 * f.Q_A * 2.4                             # full elevator, full rudder, as in frame.py
    out["elevator"] = lambda L: tail_up(L, h)
    out["tail twist"] = lambda L: tail_up(L, 0, 0.35 * h / 2)
    out["rudder"] = lambda L: L.shared([(6845.8, 0, 1702)] + [q for p in (f.on("U", 5780), f.on("U", 6490), f.on("L", 6490)) for q in (p, f.left(p))], (6.65, 0, 2.45), (0, v, 0), what="fin and rudder")
    for name, (angle, force, where, _) in tw.cases().items():
        def put(L, q=tw.on_frame(angle, force, where)):
            for s in (1, -1):
                L.at(f.TAIL_HINGE if s > 0 else f.left(f.TAIL_HINGE), (f.TAIL_HINGE[0] / 1000, s * tw.HINGE_Y / 1000, f.TAIL_HINGE[2] / 1000), q["ends"][s], "tail wheel hinge")
            L.at(f.TAIL_BAR, (tw.TOP[0] / 1000, 0, tw.TOP[1] / 1000), q["top"], "tail wheel damper")
        out["tw " + name] = put
    return out


TW = dict(land="tw hard landing on three wheels", spin="tw hard landing, wheel spins up", step="tw wheel hits a step", back="tw pulled backwards over a stone", right="tw tail swings to the right", left="tw tail swings to the left")

# ---------------------------------------------------------------- a life of bush flying
SINK = [(0, 10000), (0.5, 8600), (1, 7000), (1.5, 5400), (2, 3900), (2.5, 2700), (3, 1550), (3.5, 800), (4, 330), (4.5, 150), (5, 75), (6, 25), (7, 9), (8, 3.6), (9, 1.45), (9.4, 1.0)]      # AC 23-13A, figure A1-15, curve 1 (flying schools): ft/s, and how many of 10,000 landings are harder
ROLL = [(0, 460000), (0.05, 370000), (0.1, 190000), (0.15, 80000), (0.2, 30000), (0.25, 8500), (0.3, 2200), (0.35, 500), (0.4, 110), (0.45, 18), (0.47, 10)]                                       # figure A1-16, curve 1: load on top of the weight, and how often it is passed in 1,000 landings
STEP = np.arange(0.10, 1.001, 0.05)
MANOEUVRE = [2.37466E-01, 1.20023E-01, 6.20605E-02, 3.45611E-02, 1.99278E-02, 1.16586E-02, 6.84325E-03, 4.01154E-03, 2.34706E-03, 1.36820E-03, 7.93694E-04, 4.59287E-04, 2.65584E-04, 1.53197E-04, 8.79528E-05, 5.01008E-05, 2.81951E-05, 1.55016E-05, 8.15702E-06]      # table A1-2, upwards, for each nautical mile
GUST = [7.99040E-01, 2.39762E-01, 8.26537E-02, 2.59957E-02, 9.43467E-03, 3.74392E-03, 1.56672E-03, 6.76810E-04, 2.96910E-04, 1.31101E-04, 5.79043E-05, 2.55611E-05, 1.12764E-05, 4.97072E-06, 2.18708E-06, 9.58226E-07, 4.15769E-07, 1.76305E-07, 7.05919E-08]           # table A1-1
LOW_GUST = [4.82042, 2.07621, 7.96900E-01, 2.46602E-01, 8.89211E-02, 3.52779E-02, 1.48846E-02, 6.53546E-03, 2.94288E-03, 1.34544E-03, 6.20257E-04, 2.87768E-04, 1.34389E-04, 6.29908E-05, 2.95677E-05, 1.38490E-05, 6.43049E-06, 2.92107E-06, 1.26226E-06]                # table A1-13, patrol flights close to the ground
HARDER, ROUGH, LOW, BOUNCE = 1.10, 1 / 3, 0.30, 1.3 # own: every landing 10 % faster downwards than in a flying school, so that 1 in 10,000 is the planned hard one; one landing in three on rough ground, with bumps twice as high as on usual fields; 30 % of the way flown low; every third landing bounces once
USUAL = 0.90                                        # own: usual weight against the 940 kg that all forces are calculated for. Forces go with the weight
HITS = [(0.2, 2.0), (0.4, 0.2), (0.6, 0.02), (0.8, 0.002), (1.0, 0.0002)]                             # own: stones and holes for one wheel. Part of the planned rock hit, times for each landing


def gust_g() -> float:
    """The planned gust at cruise speed, in G on top of the weight: old rule with 30 ft/s."""
    ar = b2.SPAN**2 / b2.S
    a = 2 * math.pi * ar / (2 + math.sqrt(4 + ar**2))
    w = f.M * 2.2046 / (b2.S * 10.764)                                         # pounds for each square foot
    mu = 2 * w / (0.002378 * 32.2 * b2.S / b2.SPAN * 3.281 * a)
    return 0.88 * mu / (5.3 + mu) * 30 * 105 * a / (498 * w)


def bins(table, scale=1.0) -> list:
    """(value at the upper third of the step, how often) from a table of (value, times passed)."""
    q = [((a + 2 * b) / 3 * scale, n - m) for (a, n), (b, m) in zip(table, table[1:])]
    return q + [(table[-1][0] * scale, table[-1][1])]


@lru_cache(None)
def _touch(sink) -> tuple:
    """Highest force on a main wheel, in parked loads, and on the tail wheel, N."""
    return t.drop(sink, f.M, **t.GEAR_NEW)["peak"], tw.landing(sink, f.M)["wheel"]


def events(harder=HARDER, rough=ROUGH, low=LOW, stones=1.0) -> list:
    """(family, times for each landing, moments). A moment is a dictionary: unit load -> how much of it."""
    out = []
    add = lambda fam, n, *moments: out.append((fam, n, moments)) if n > 0 else None
    mix = lambda *ds: {k: sum(d.get(k, 0) for d in ds) for k in {k for d in ds for k in d}}
    times = lambda k, d: {q: k * v for q, v in d.items()}
    share = 0.178                                                              # of the weight on the tail wheel when parked
    tail_still = share * f.M * G / f.LEG / (tw.landing(t.SINK, t.LONG_MASS)["wheel"] / f.LEG)
    parked = {"right up": 1 - share, "left up": 1 - share, TW["land"]: tail_still}
    air = {"fly slow": 1.0, "engine": 0.5}
    limit = tw.landing(t.SINK, t.LONG_MASS)["wheel"]
    for sink, n in bins(SINK, 0.3048 * harder):
        n *= BOUNCE / 10000
        p, tail = _touch(round(sink, 6))
        tail /= limit
        c, q = math.cos(math.radians(12)), math.sin(math.radians(12))
        leg = lambda s, up, aft, out_=0.0, tilt=False: {f"{s} up": up * c + aft * q, f"{s} aft": aft * c - up * q, f"{s} out": out_} if tilt else {f"{s} up": up, f"{s} aft": aft, f"{s} out": out_}
        for part, kind in ((0.50, "three"), (0.20, "main"), (0.10, "right"), (0.10, "left"), (0.025, "right in"), (0.025, "right out"), (0.025, "left in"), (0.025, "left out")):
            lift = {"lift": 1.0}
            if kind in ("three", "main"):
                two = lambda up, aft: mix(leg("right", up, aft, tilt=kind == "three"), leg("left", up, aft, tilt=kind == "three"))
                m = [mix(lift, two(p, 0.25 * p)), mix(lift, two(p, 0)), mix(lift, two(0.8 * p, -0.2 * p))]                                        # wheels spin up, highest push, arms spring forward again
                if kind == "three":
                    m += [mix(lift, two(0.8 * p, 0), {TW["spin"]: tail}), mix(lift, two(0.5 * p, 0), {TW["land"]: tail})]
            elif kind in ("right", "left"):
                m = [mix(lift, leg(kind, p, 0.25 * p)), mix(lift, leg(kind, p, 0)), mix(lift, leg(kind, 0.8 * p, -0.2 * p))]
            else:
                s, way = kind.split()
                m = [mix(lift, leg(s, 0.65 * p, 0, (1.0 if way == "out" else -1.0) * min(1.0, 0.65 * p)))]
            add("landing", n * part, air, parked, *m)
    for g, n in [(2 * g, n * rough) for g, n in bins(ROLL)] + [(g, n * (1 - rough)) for g, n in bins(ROLL)]:      # rolling over bumps, rough and usual ground
        n /= 1000
        both = {"right up": g, "left up": g, "right aft": 0.3 * g, "left aft": 0.3 * g, TW["land"]: g * tail_still}
        add("rolling", 0.5 * n, mix(parked, both), mix(parked, times(-1, both)))
        for s in ("right", "left"):
            one = {f"{s} up": g, f"{s} aft": 0.3 * g}
            add("rolling", 0.25 * n, mix(parked, one), mix(parked, times(-1, one)))
    for (r, n), (_, m) in zip(HITS, HITS[1:] + [(0, 0)]):
        n = (n - m) * stones
        for s in ("right", "left"):
            add("stones and holes", n / 2, parked, mix(parked, {f"{s} axle up": 2.0 * r, f"{s} axle aft": 1.5 * r}))
        add("tail wheel", n, parked, mix(parked, {TW["step"]: r}))
    brake = lambda r, a, b: {"right up": 0.33 * r, "left up": 0.33 * r, "right aft": 0.8 * 1.33 * r * a, "left aft": 0.8 * 1.33 * r * b}
    for r, n in ((0.3, 4.0), (0.6, 1.0), (1.0, 0.05)):
        add("brakes and turns", n, parked, mix(parked, brake(r, 1, 1)))
        for a, b in ((1, 0), (0, 1)):
            add("brakes and turns", n / 2, parked, mix(parked, brake(r, a, b)))
    slide = lambda r: {"right up": 0.33 * r, "left up": 0.33 * r, "right out": 1.0 * r, "left out": -0.66 * r}
    slide_l = lambda r: {"right up": 0.33 * r, "left up": 0.33 * r, "left out": 1.0 * r, "right out": -0.66 * r}
    for r, n in ((0.2, 4.0), (0.5, 0.2), (1.0, 0.005)):
        add("brakes and turns", n, mix(parked, slide(r)), mix(parked, slide_l(r)))
        add("tail wheel", n, mix(parked, {TW["right"]: r}), mix(parked, {TW["left"]: r}))
    add("tail wheel", 0.3, parked, mix(parked, {TW["back"]: 0.5}))
    gust = [(1 - low) * a + low * b for a, b in zip(GUST, LOW_GUST)]
    g = gust_g()
    for x, n in bins(list(zip(STEP, gust))):
        add("gusts", n * MILES, {"fly fast": 1 + g * x, "engine": 0.7}, {"fly fast": 1 - g * x, "engine": 0.7})
    for x, n in bins(list(zip(STEP, MANOEUVRE))):
        add("manoeuvres", n * MILES, {"fly slow": 1.0, "engine": 0.7}, {"fly slow": 1 + (t.LIMIT_G - 1) * x, "engine": 0.7, "roll": x}, {"fly slow": 1 + (t.LIMIT_G - 1) * x, "engine": 0.7, "roll": -x})
    level = {"fly fast": 1.0, "engine": 0.7}
    for r, n in ((0.2, 10.0), (0.5, 1.0), (1.0, 0.002)):
        add("ailerons and tail", n, mix(level, {"roll": 2 * r}), mix(level, {"roll": -2 * r}))
        add("ailerons and tail", n, mix(level, {"elevator": r}), mix(level, {"elevator": -r}))
        add("ailerons and tail", n, mix(level, {"rudder": r, "tail twist": r}), mix(level, {"rudder": -r, "tail twist": -r}))
        add("engine", 0.5 * n, mix(level, {"engine side": 1.5 * r}), mix(level, {"engine side": -1.5 * r}))
    add("engine", 3.0, parked, mix(parked, {"engine": 1.0}))
    return out


# ---------------------------------------------------------------- what every place feels for each unit load
AROUND = np.linspace(0, 2 * math.pi, 12, endpoint=False)


@lru_cache(None)
def answers(sizes=None) -> dict:
    """Unit load -> stress around every tube end, stress in the wall of the carrying tube at every corner, and force on every bolt. MPa and N."""
    sizes = dict(sizes) if sizes else f.SIZES
    model, units = f.Model(f.tubes()), _units()
    col, logs = [], []
    for put in units.values():
        L = f.Loads(model); put(L)
        f.balance(model, L, sizes)
        col.append(L.f); logs.append(L.log)
    *_, e = f.solve(model, sizes, np.array(col).T, ends=True)
    tab = f.table(model, sizes)
    c, s = np.cos(AROUND)[None, None, :, None], np.sin(AROUND)[None, None, :, None]
    pull, my, mz = e[:, 6], np.stack([e[:, 4], e[:, 10]], 1), np.stack([e[:, 5], e[:, 11]], 1)                    # member, end, unit
    q = j.saddles()
    v, extra = q["v"], q["extra"]
    n = len(v["m"])
    off = np.zeros((len(model.members), 2))                                    # the crack starts beside the seam, not in the middle of the corner: this far along the tube, m
    for k in range(n):
        m, end, b = v["m"][k], v["end"][k], v["base"][k]
        off[m, end] = v["d0"][k] / 2000 / v["sin"][k]
        for i, (_, a_, b_, _) in enumerate(model.members):                     # the tube that runs on: beside the widest tube standing on it
            for e_, node in enumerate((a_, b_)):
                if node == v["node"][k] and (i, e_) not in set(zip(v["m"].tolist(), v["end"].tolist())):
                    off[i, e_] = max(off[i, e_], v["d"][k] / 2000 / v["sin"][k])
    off = np.minimum(off, 0.4 * model.length[:, None]) / model.length[:, None]
    part = np.stack([off[:, 0], 1 - off[:, 1]], 1)[:, :, None]                 # bending changes in a straight line from one end to the other
    my, mz = (np.stack([-w[:, 0] * (1 - part[:, i]) + w[:, 1] * part[:, i] for i in (0, 1)], 1) for w in (my, mz))
    toe = ((pull / tab["a"])[:, None, None, :] + (my[:, :, None] * s - mz[:, :, None] * c) / tab["z"][:, None, :, None]) / 1e6
    away = np.array([(1 if v["end"][k] == 0 else -1) * (model.p[model.members[v["m"][k]][2]] - model.p[model.members[v["m"][k]][1]]) for k in range(n)])
    away /= np.linalg.norm(away, axis=1)[:, None]
    along = np.array([model.p[model.members[b][2]] - model.p[model.members[b][1]] for b in v["base"]])
    along /= np.linalg.norm(along, axis=1)[:, None]
    across = np.cross(along, away); across /= np.maximum(np.linalg.norm(across, axis=1), 1e-9)[:, None]
    radial = np.cross(across, along)
    wall = np.zeros((n, len(AROUND), len(units)))
    a, z = tab["a"][v["m"]][:, 0], tab["z"][v["m"]][:, 0]
    thick = np.hypot(v["t0"], extra)
    slim = v["d0"] / 2 / thick
    size = (v["wall"] / thick) * np.sqrt(slim / 12) / 0.707                    # 1 for the 45 degree corner with equal walls that the class of 45 MPa in EN 1993-1-9 stands for (table 8.7); it halves when the carrying wall is twice as thick, as there
    for k in range(n):
        m, end = v["m"][k], v["end"][k]
        own = pull[m] / a[k] * v["sin"][k]
        for i in range(n):                                                     # other tubes on the same carrying tube: pulling on both sides makes it oval, push and pull side by side cancel (factor alpha of AWS D1.1)
            if v["node"][i] == v["node"][k] and (v["base"][i] == v["base"][k] or abs(along[i] @ along[k]) > 0.99):
                turn = math.atan2(radial[i] @ across[k], radial[i] @ radial[k])
                own = own + 0.7 * pull[v["m"][i]] * v["sin"][i] / a[k] * math.cos(2 * turn)
        rot = _axes(model, m)
        moment = np.einsum("ji,jc->ic", rot, e[m, 6 * end + 3:6 * end + 6])
        flat, out = across[k] @ moment, np.cross(across[k], away[k]) @ moment  # bending in the plane of the two tubes counts two thirds, across it one and a half
        bend = v["sin"][k] * (0.67 * flat[None] * np.cos(AROUND)[:, None] + 1.5 * out[None] * np.sin(AROUND)[:, None]) / z[k]
        wall[k] = (own[None] + bend) * size[k] / 1e6
    wall[v["plate"]] = 0
    bolts = {}
    for c_, log in enumerate(logs):
        for key, val in log.items():
            bolts.setdefault(key, np.zeros((len(val), len(units))))[:, c_] = val
    return dict(units=list(units), model=model, sizes=sizes, toe=toe, wall=wall, v=v, extra=extra, bolts=bolts)


def _axes(model, m) -> np.ndarray:
    from .b3s import beam_matrix
    _, a, b, _ = model.members[m]
    return beam_matrix(model.p[a], model.p[b], 1, 1, 1, 1, 1)[1][:3, :3]


@lru_cache(None)
def arm_answers(sizes=None) -> dict:
    """The same for the right wheel arm, for one parked load upwards, aft and outwards at the ground and at the axle."""
    hub = f.leg_points()[0]
    ground, axle = tuple(j.to_arm((hub[0], 1050, 1000 * f.GROUND))), (1680, 1050, 370)
    cases = {"right up": ((0, 0, 1), ground), "right aft": ((1, 0, 0), ground), "right out": ((0, 1, 0), ground), "right axle up": ((0, 0, 1), axle), "right axle aft": ((1, 0, 0), axle)}
    tubes, part = j.arm_ends(dict(sizes) if sizes else None, {k: (j.to_arm(np.array(w) * f.LEG, 0.0, True), p) for k, (w, p) in cases.items()})
    out = []
    for (g, a, b, s, axes), e in zip(tubes, part):
        level = np.cross(axes[0], (0, 0, 1.0)); level /= np.linalg.norm(level)
        for end, at in enumerate((a, b)):
            z = e[6 * end:6 * end + 6]
            turn = axes[1][:, None] * z[4] + axes[2][:, None] * z[5]
            up, side = level @ turn, np.cross(axes[0], level) @ turn
            zu, zs = s.get("z_up", s["z"]), s.get("z_side", s["z"])
            out.append((g, at, s["w"] * 1000, (e[6] / s["a"] + up / zu * np.cos(AROUND)[:, None] + side / zs * np.sin(AROUND)[:, None]) / 1e6))
    return dict(units=list(cases), places=out)


# ---------------------------------------------------------------- add it all up
def _moments(ev, units) -> list:
    """For each event a table: moments, units."""
    at = {u: i for i, u in enumerate(units)}
    out = []
    for fam, n, ms in ev:
        q = np.zeros((len(ms), len(units)))
        for r, m in enumerate(ms):
            for k, v in m.items():
                if k in at:
                    q[r, at[k]] = v * USUAL
        out.append((fam, n, q))
    return out


def wear(stress, table, kind, wall=1.65, better=1.0) -> dict:
    """Used-up part of the life for each landing, by family. stress: places..., units. The worst point around each tube counts."""
    total = {}
    for fam, n, q in table:
        s = stress @ q.T
        swing = (s.max(-1) - s.min(-1)) / better
        total[fam] = total.get(fam, 0) + n / life(swing, kind, wall)
    return total


def bolt_wear(vec, table, make) -> dict:
    """For forces that also change direction: the swing is the longest way between two moments."""
    total = {}
    for fam, n, q in table:
        p = (vec @ q.T).T
        swing = max(float(np.linalg.norm(a - b)) for a in p for b in p)
        total[fam] = total.get(fam, 0) + n / float(make(swing))
    return total


def _worst(part) -> tuple:
    d = sum(part.values())
    k = int(np.argmax(d))
    return float(d.ravel()[k]), k, {q: float(v.ravel()[k]) for q, v in part.items()}


def frame_life(ev=None, sizes=None, better=1.0) -> list:
    """Every tube end and every corner of the frame: landings to a first crack, middle estimate."""
    q = answers(sizes)
    model, v, tab = q["model"], q["v"], _moments(ev or events(), q["units"])
    walls = np.array([f.section(*q["sizes"][g])["w"] * 1000 for g in model.groups])
    toe, wall = wear(q["toe"], tab, "tube", walls[:, None, None], better), wear(q["wall"], tab, "wall", better=better)
    out = []
    d = sum(toe.values())
    for m, g in enumerate(model.groups):
        for end in (0, 1):
            k = int(d[m, end].argmax())
            node = model.members[m][1 + end]
            more = 1.0 if v["plate"][v["node"] == node].any() else ON_TUBE
            out.append(dict(kind="beside the seam", tube=g, on="", place=(1000 * model.p[node]).round().tolist(), wear=float(d[m, end, k]) / more, why={a: float(b[m, end, k]) / more for a, b in toe.items()}, member=m, end=end))
    d = sum(wall.values())
    for i in range(len(v["m"])):
        if v["plate"][i]:
            continue
        k = int(d[i].argmax())
        out.append(dict(kind="wall of the carrying tube", tube=model.groups[v["m"][i]], on=model.groups[v["base"][i]], place=(1000 * model.p[v["node"][i]]).round().tolist(), wear=float(d[i, k]), why={a: float(b[i, k]) for a, b in wall.items()}, seam=i))
    return sorted(out, key=lambda r: -r["wear"])


ACROSS = (1163, 1152, 1260, 1468, 1580, 1600, 1648, 1652, 1680, 1150)          # x, mm: seams that run across the arm. The others run along it


def arm_life(ev=None, sizes=None, better=1.0) -> list:
    q = arm_answers(sizes)
    tab = _moments(ev or events(), q["units"])
    out = []
    for g, at, w, s in q["places"]:
        across = min(abs(at[0] - x) for x in ACROSS) < 3
        d, k, why = _worst(wear(s, tab, "tube" if across else "seam", w, better if across else 1.0))
        out.append(dict(kind="beside the seam" if across else "seam along the tube", tube=g, place=[round(x) for x in at], wear=d, why=why))
    return sorted(out, key=lambda r: -r["wear"])


def bolt_life(ev=None) -> list:
    """Bolts in shear and the plates or eyes around them."""
    q = answers(None)
    tab = _moments(ev or events(), q["units"])
    out = []
    for name, (what, d, outer, inner, _, single) in j.NEW.items():
        if what.startswith("parachute"):
            continue                                                           # used once
        both = [(k, v) for k, v in q["bolts"].items() if k[0] == what and k[1] != "all"]
        sides = 1 if single else 2
        best = None
        for (_, place), vec in both:
            for part, kind, area in (("bolt", "bolt", sides * math.pi * d**2 / 4), ("outer plates", "lug", sides * outer[0] * (outer[1] - d)), ("inner eye", "lug", inner[0] * (inner[1] - d))):
                why = bolt_wear(vec[:3], tab, lambda s: life(s / area, kind))
                r = dict(kind=part, tube=name, wear=sum(why.values()), why=why)
                best = r if best is None or r["wear"] > best["wear"] else best
        out.append(best)
    return sorted(out, key=lambda r: -r["wear"])


def strut_life(ev=None) -> list:
    """The aluminium strut tubes at the bolts of their steel ends."""
    q = answers(None)
    tab = _moments(ev or events(), q["units"])
    out = []
    for k, (d, w, _) in j.ALU_TUBE.items():
        area = math.pi * (d - w) * w - 2 * j.AN["AN5"] * w
        vec = q["bolts"]["strut " + k, 1]
        why = bolt_wear(vec[:3], tab, lambda s: life(s / area, "aluminium"))
        out.append(dict(kind="aluminium at the end bolts", tube=f"{k} strut", wear=sum(why.values()), why=why))
    return out


def mount_life(ev=None, better=1.0) -> dict:
    """Engine mount: eight tubes that push and pull, with 30 % on top for bending."""
    q = answers(None)
    tab = _moments(ev or events(), q["units"])
    s = f.section(*j.MOUNT)
    a, b = (np.array([x[k] for x in j.MOUNT_ENDS], float) / 1000 for k in (0, 1))
    l = np.linalg.norm(b - a, axis=1); u = (b - a) / l[:, None]
    g = np.hstack([u, np.cross(a, u)]).T
    k = np.diag(s["a"] / l)
    n = k @ g.T @ np.linalg.solve(g @ k @ g.T, q["bolts"]["engine and propeller", "all"])
    d, _, why = _worst(wear(1.3 * n[:, None, :] / s["a"] / 1e6, tab, "tube", s["w"] * 1000, better))
    shake = 0.10 * 422 / 2                                                     # own: what the rubber lets through of the torque swings, 10 % of the mean torque each way, Nm: halved for the two ways
    m = k @ g.T @ np.linalg.solve(g @ k @ g.T, np.array([0, 0, 0, 2 * shake, 0, 0.0]) + np.hstack([[0, 0, 0], np.zeros(3)]))
    return dict(kind="beside the seam", tube="engine mount", wear=d, why=why, shake=float(1.3 * np.abs(m).max() / s["a"] / 1e6))


def wood_life(ev=None) -> dict:
    """Wooden wing beams: the top of every swing against the strength of a glued joint."""
    wear_, why = 0.0, {}
    full = t.LIMIT_G * 1.5 / 0.95                                              # G at which the beam breaks: used to 95 % at the planned breaking load
    for fam, n, ms in ev or events():
        top = max(abs(m.get("fly slow", 0) + m.get("fly fast", 0) + 0.67 * m.get("lift", 0)) + 0.25 * abs(m.get("roll", 0)) for m in ms)
        why[fam] = why.get(fam, 0) + n / float(life(top / full, "wood"))
    return dict(kind="glue joints and wood", tube="wing beams", wear=sum(why.values()), why=why)


TAIL_LEG = 0.95                     # share of the strength the leg of the tail wheel uses at its hardest planned load


def tail_leg_life(ev=None, better=1.0) -> dict:
    """Leg of the tail wheel: every load as a part of the planned one, with the stress the static check found there."""
    lim = {n: 552.0 / 1.5 for n in TW.values()}
    why = {}
    for fam, n, ms in ev or events():
        s = [sum(v * lim[k] * (-1 if k == TW["left"] else 1) for k, v in m.items() if k in lim) for m in ms]
        why[fam] = why.get(fam, 0) + n / float(life(TAIL_LEG * (max(s) - min(s)) / better, "tube", 1.47))
    return dict(kind="beside the seam", tube="tail wheel leg", wear=sum(why.values()), why=why)


# ---------------------------------------------------------------- what helps, how sure it is, and where to look
TAPERED = [610.0, 325.0, 279.0, 281.7, 270.9, 197.3]            # thousands of turns at 21 ksi in NACA TN 1262, table 9: seams in three layers that run out long and flat, 5 mm on the plate and 10 mm along the tube (tests 480D and 507)
TAPER = 4.0                         # own caution: so many times the life. The six tests lived about 14 times as long as the line through the ordinary seams
SEAM_KG = 0.010                     # more filler metal for one such seam, measured from the seams in the 3D model
COLLAR = (1680, 884, 370)           # where the axle leaves its collar on the arm, as drawn
HARD_PIN = 90.0                     # MPa, own choice of class for a hardened axle without a seam that rubs in its collar. A plain bar has 160 in EN 1993-1-9
AREAS = {                           # name -> joints in mm, right side. Every place counts for the nearest one
    "lugs of the wheel arms": [(1150, 275, 757), (1150, 565, 757)],
    "mount of the wheel damper": [(1450, 430, 786), (1450, 538, 925), (1450, 764, 1010)],
    "foot of the wing struts and rear door post": [(1850, 538, 925), (1935, 538, 925), (1935, 326, 786)],
    "front corners below the engine": [(1118, 372, 830), (1118, 478, 938)],
    "windscreen posts and front wing mount": [(1118, 379, 1604), (1450, 432, 1615), (1980, 445, 2076), (1935, 190, 2037)],
    "rear wing mount and roof": [(2742, 470, 2250), (3100, 445, 2076), (2770, 445, 2076)],
    "side of the baggage room": [(3100, 538, 1586), (3100, 326, 786), (3600, 326, 786), (3600, 445, 2000), (2770, 538, 925)],
    "tail and tail wheel mount": [(5780, 100, 1400), (6085, 90, 1340), (6490, 64, 1593), (6845, 0, 1702)],
}


def area(place) -> str:
    p = np.array([place[0], abs(place[1]), place[2]], float)
    return min(AREAS, key=lambda k: min(float(np.linalg.norm(p - q)) for q in np.array(AREAS[k], float)))


def pin_axle(ev=None) -> float:
    """Wear for each landing of an axle that sits in a collar without a seam where it bends most."""
    q = arm_answers(None)
    tab = _moments(ev or events(), q["units"])
    s = next(s for g, at, w, s in q["places"] if g == "axle" and round(at[1]) == 838)
    lever = (1050 - COLLAR[1]) / (1050 - 838)
    knee = lambda x: MIDDLE * np.where(x > HARD_PIN * 0.737, 2e6 * (HARD_PIN / np.maximum(x, 1e-3)) ** 3, 5e6 * (HARD_PIN * 0.737 / np.maximum(x, 1e-3)) ** 5)
    d = 0
    for _, n, m in tab:
        x = s @ m.T * lever
        d = d + n / knee(x.max(-1) - x.min(-1))
    return float(np.max(d))


def everything(ev=None, sizes=None, seams_only=False) -> dict:
    """All places together, worst first."""
    ev = ev or events()
    if seams_only:
        return dict(frame=frame_life(ev, sizes), arm=arm_life(ev), mount=[mount_life(ev)], leg=[tail_leg_life(ev)])
    return dict(frame=frame_life(ev, sizes), arm=arm_life(ev), bolts=bolt_life(ev), struts=strut_life(ev), mount=[mount_life(ev)], wood=[wood_life(ev)], leg=[tail_leg_life(ev)])


def welded(all_) -> list:
    """Places beside seams, those of the wheel arms twice because there are two arms."""
    out = [dict(r, area=area(r["place"])) for r in all_["frame"]]
    for r in all_["arm"]:
        out += [dict(r, area="wheel arms")] * 2
    return out + [dict(all_["mount"][0], area="engine mount"), dict(all_["leg"][0], area="leg of the tail wheel")]


def improved(rows, goal=GOAL, axle=None) -> tuple:
    """Long flat seams at every place that would crack before the goal, and an axle without a seam. Returns the new rows and the places changed."""
    out, changed = [], []
    for r in rows:
        if r["tube"] == "axle" and r["kind"] == "beside the seam":
            out.append(dict(r, wear=axle if axle and round(r["place"][1]) == 838 else 1e-9, kind="axle in its collar"))
        elif r["kind"] == "beside the seam" and 1 / max(r["wear"], 1e-12) < goal:
            out.append(dict(r, wear=r["wear"] / TAPER)); changed.append(r)
        else:
            out.append(r)
    return out, changed


SCATTER = (0.28, 0.30)              # of log10(life): from one seam to the next, as in the tests; and one for the whole study, own: loads and stresses could both be wrong


def first_crack(rows, runs=4000, seed=1) -> dict:
    """Landings until the first small crack anywhere. Hundreds of seams: the unluckiest one decides, so this comes much earlier than the middle life of the worst seam."""
    w = np.log10(np.maximum([r["wear"] for r in rows], 1e-12))
    w = -np.sort(-w)[:400]
    rng = np.random.default_rng(seed)
    n = (-w[None] + rng.normal(0, SCATTER[0], (runs, len(w)))).min(1) + rng.normal(0, SCATTER[1], runs)
    return {k: float(10 ** np.percentile(n, p)) for k, p in (("early", 10), ("middle", 50), ("late", 90))}


def by_area(rows) -> dict:
    """Area -> landings of its weakest place, what wears it, and how many places come before the goal."""
    out = {}
    for r in rows:
        q = out.setdefault(r["area"], dict(landings=math.inf, soon=0))
        q["soon"] += 1 / max(r["wear"], 1e-12) < GOAL
        if 1 / max(r["wear"], 1e-12) < q["landings"]:
            why = {k: v / sum(r["why"].values()) for k, v in r["why"].items()}
            q.update(landings=1 / max(r["wear"], 1e-12), tube=r["tube"], place=r.get("place"), why=dict(sorted(why.items(), key=lambda x: -x[1])[:3]))
    return dict(sorted(out.items(), key=lambda x: x[1]["landings"]))


def weakest(rows) -> float:
    return 1 / max(r["wear"] for r in rows)


def what_if() -> dict:
    """The weakest seam and the first crack anywhere for other ways of using the aircraft."""
    out = {}
    for name, k in {"as planned": {}, "only smooth ground": dict(rough=0.0), "only rough ground": dict(rough=1.0), "landings 25 % harder": dict(harder=HARDER * 1.25),
                    "three times as many stones and holes": dict(stones=3.0), "always flown low": dict(low=1.0)}.items():
        ev = events(**k)
        rows = welded(everything(ev, seams_only=True))
        out[name] = dict(weakest=weakest(rows), first=first_crack(rows)["middle"], frame=1 / next(r["wear"] for r in rows if r["area"] not in ("wheel arms", "engine mount", "leg of the tail wheel")))
    return out


def heavier(rows, share=1.066) -> list:
    """B3 Plus: 1,045 instead of 980 kg. Forces grow with the weight, wear with a power of 2.06 for the tested seams."""
    return [dict(r, wear=r["wear"] * share ** tested()[0]) for r in rows]


@lru_cache(None)
def study() -> dict:
    ev = events()
    all_ = everything(ev)
    rows = welded(all_)
    better, changed = improved(rows, axle=pin_axle(ev))
    ends = {(r["tube"], tuple(r.get("place", ()))): 2 if r["area"] == "wheel arms" else 1 for r in changed}      # there are two arms
    bare = lambda q: dict(landings=1 / max(q["wear"], 1e-12), kind=q["kind"], part=q["tube"])
    return dict(curve=dict(zip(("slope", "a", "scatter"), tested())), gust_g=gust_g(), goal=GOAL, safe=SAFE,
                now=dict(weakest=weakest(rows), first=first_crack(rows), areas=by_area(rows)),
                better=dict(weakest=weakest(better), first=first_crack(better), areas=by_area(better), seams=sum(ends.values()), kg=sum(ends.values()) * SEAM_KG, axle=1 / pin_axle(ev)),
                plus=dict(weakest=weakest(heavier(better)), first=first_crack(heavier(better))),
                bolts=[bare(r) for r in all_["bolts"]], struts=[bare(r) for r in all_["struts"]], wood=bare(all_["wood"][0]), shake=all_["mount"][0]["shake"], what_if=what_if())


if __name__ == "__main__":
    import json
    print(json.dumps(study(), indent=1, default=lambda v: float(v)))
