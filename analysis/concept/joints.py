"""Weld seams, bolts and lugs of the steel frame and the tail wheel: a first check of every tube end and of the bolts that hold wing, struts, landing gear,
engine, tail, parachute and tail wheel. Loads come from the load cases in frame.py and tailwheel.py.

Sources: lugs and pins after the Air Force stress manual, https://engineeringlibrary.org/reference/lug-analysis-air-force-stress-manual (Eq. 9-7, 9-12, 9-14, 9-15a).
Fitting factor 1.15: the old 14 CFR 23.625. Tube walls under a seam: the formulas for round tubes in EN 1993-1-8 (written from memory, an engineer must confirm them).
Lengths in mm, forces in N, stresses in N per mm2 (MPa).
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from . import frame as f, tailwheel as tw

FACTOR, FIT = 1.5, 1.15                 # to breaking; extra for bolts and lugs that were never tested
BOLT_PULL, BOLT_SHEAR = 862.0, 517.0    # AN bolts, 125,000 and 75,000 psi
PIN_YIELD = 1.56                        # a round pin bends further than the elastic sum says, value of the manual for ductile pins
PLATE, PLATE_YIELD = 552.0, 517.0       # 4130 next to a weld, as in frame.py
WIRE = 483.0                            # welding wire ER70S-2, 70,000 psi. In shear 0.6 of that
THROAT = 0.707                          # thickness of a corner seam against its leg
SOFT = 0.9                              # the corner formulas were tested on softer steel than 4130. The code asks for this cut


# ---------------------------------------------------------------- bolts and lugs
def lug_force(d, t, w, e, strong=PLATE) -> float:
    """Breaking force of one plate with a hole. w: width at the hole, e: middle of the hole to the nearest edge. Simple shear-out, a little below the curves of the manual."""
    return strong * min(1.5 * d * t, 2 * (e - d / 2) * t * 0.6, 0.9 * (w - d) * t)


def bolt(load, d, outer, inner, gap=0.5, single=False) -> dict:
    """Share of the breaking load used. outer and inner: (thickness, width, edge distance, strength). outer is one of two plates unless single.
    The bolt bends least when the force passes close to the gap, so the plates only use the width they need (Eq. 9-15a)."""
    sides = 1 if single else 2
    need = load * FACTOR * FIT
    shear = need / (sides * math.pi * d**2 / 4 * BOLT_SHEAR)
    out = need / sides / lug_force(d, *outer)
    mid = need / lug_force(d, *inner)
    strong = 0.0982 * PIN_YIELD * d**3 * BOLT_PULL
    low, high = 1e-6, 100.0                                                    # share of this load that the bolt can carry in bending
    for _ in range(60):
        s = math.sqrt(low * high)
        p = s * need / sides
        b1, b2 = p / (1.5 * d * outer[3]), p / (1.5 * d * inner[3])
        fits = b1 <= outer[0] and b2 <= inner[0] / (1 if single else 2)
        low, high = (s, high) if fits and p * (b1 / 2 + b2 / 2 + gap) <= strong else (low, s)
    return dict(shear=shear, plates=out, middle=mid, bends=1 / low, worst=max(shear, out, mid, 1 / low))


STEEL, BRONZE, ALU, EYE = PLATE, 400.0, 290.0, 700.0        # welded plate, bearing bronze, 6061-T6, hardened eye of a bought damper
# name -> (load in frame.py, bolt, outer plate, inner plate, gap, single, first drawing)
OLD = {
    "wing root, front": ("wing root front", 10.0, (4.0, 34.0, 17.0, 621.0), (36.0, 40.0, 17.0, STEEL), 0.5, False),
    "wing root, rear": ("wing root rear", 10.0, (4.0, 34.0, 17.0, 621.0), (28.0, 40.0, 17.0, STEEL), 0.5, False),
    "strut foot, front strut": ("strut front", 10.0, (6.0, 30.0, 16.0, STEEL), (20.0, 34.0, 17.0, 621.0), 0.0, False),
    "strut foot, rear strut": ("strut rear", 10.0, (6.0, 30.0, 16.0, STEEL), (20.0, 34.0, 17.0, 621.0), 0.0, False),
    "strut top, front": ("strut front", 10.0, (4.0, 36.0, 18.0, 621.0), (36.0, 34.0, 17.0, 621.0), 0.5, False),
    "strut top, rear": ("strut rear", 10.0, (4.0, 36.0, 18.0, 621.0), (28.0, 34.0, 17.0, 621.0), 0.5, False),
    "damper, upper bolt": ("damper", 12.0, (6.0, 56.0, 15.0, STEEL), (36.0, 44.0, 22.0, EYE), 10.0, False),
    "damper, lower bolt": ("damper", 12.0, (8.0, 60.0, 20.0, STEEL), (24.0, 40.0, 20.0, EYE), 2.0, False),
    "wheel arm, inner lug": ("arm lug in", 16.0, (12.0, 52.0, 26.0, STEEL), (8.6, 40.0, 20.0, BRONZE), 0.4, True),
    "wheel arm, outer lug": ("arm lug out", 16.0, (12.0, 52.0, 26.0, STEEL), (8.6, 40.0, 20.0, BRONZE), 0.4, True),
    "tail wheel damper, upper bolt": ("tail wheel damper", 12.0, (4.0, 26.0, 12.5, STEEL), (25.0, 25.0, 12.5, EYE), 1.0, False),
    "tail wheel damper, knee bolt": ("tail wheel damper", 12.0, (5.0, 30.0, 15.0, STEEL), (14.0, 25.0, 12.5, EYE), 0.5, False),
    "tail wheel link, elbow bolt": ("tail wheel damper", 12.0, (5.0, 30.0, 15.0, STEEL), (15.0, 34.0, 17.0, STEEL), 0.5, False),
    "tail wheel hinge": ("tail wheel hinge", 12.0, (12.0, 32.0, 16.0, STEEL), (12.0, 31.7, 15.8, STEEL), 1.0, True),
}


AN = {"AN3": 4.76, "AN4": 6.35, "AN5": 7.94, "AN6": 9.53, "AN7": 11.11, "AN8": 12.70, "AN10": 15.88}      # inch bolts as they are sold: diameter in mm
CHROMOLY = 621.0                                            # 4130 plate that is not welded, 90,000 psi
NEW = {
    "wing root, front": ("wing root front", AN["AN7"], (4.0, 34.0, 17.0, CHROMOLY), (36.0, 40.0, 20.0, STEEL), 0.5, False),
    "wing root, rear": ("wing root rear", AN["AN7"], (2.5, 34.0, 17.0, CHROMOLY), (28.0, 40.0, 20.0, STEEL), 0.5, False),
    "strut foot, front strut": ("strut front", AN["AN7"], (4.8, 34.0, 18.0, STEEL), (6.4, 38.0, 19.0, STEEL), 0.5, False),
    "strut foot, rear strut": ("strut rear", AN["AN7"], (4.8, 34.0, 18.0, STEEL), (5.0, 36.0, 18.0, STEEL), 0.5, False),
    "strut top, front": ("strut front", AN["AN7"], (3.2, 36.0, 18.0, CHROMOLY), (6.4, 38.0, 19.0, STEEL), 0.5, False),
    "strut top, rear": ("strut rear", AN["AN7"], (2.5, 36.0, 18.0, CHROMOLY), (5.0, 36.0, 18.0, STEEL), 0.5, False),
    "damper, upper bolt": ("damper", AN["AN10"], (6.0, 56.0, 22.0, STEEL), (36.0, 44.0, 22.0, EYE), 10.0, False),
    "damper, lower bolt": ("damper", AN["AN8"], (8.0, 60.0, 17.0, STEEL), (24.0, 40.0, 20.0, EYE), 2.0, False),
    "wheel arm, inner lug": ("arm lug in", AN["AN10"], (8.0, 52.0, 26.0, STEEL), (12.0, 40.0, 20.0, BRONZE), 0.4, True),
    "wheel arm, outer lug": ("arm lug out", AN["AN10"], (8.0, 52.0, 26.0, STEEL), (12.0, 40.0, 20.0, BRONZE), 0.4, True),
    "tail wheel damper, upper bolt": ("tail wheel damper", AN["AN8"], (5.0, 27.0, 13.5, STEEL), (25.0, 27.0, 13.5, EYE), 1.0, False),
    "tail wheel damper, knee bolt": ("tail wheel damper", AN["AN8"], (5.0, 30.0, 15.0, STEEL), (14.0, 27.0, 13.5, EYE), 0.5, False),
    "tail wheel link, elbow bolt": ("tail wheel damper", AN["AN8"], (5.0, 30.0, 15.0, STEEL), (15.0, 34.0, 17.0, STEEL), 0.5, False),
    "tail wheel hinge": ("tail wheel hinge", AN["AN8"], (12.0, 32.0, 16.0, STEEL), (12.0, 31.7, 15.8, STEEL), 1.0, True),
    "engine mount, each corner": ("engine and propeller", AN["AN6"], (6.0, 30.0, 15.0, STEEL), (6.0, 30.0, 15.0, STEEL), 0.5, True),
    "parachute strap": ("parachute strap 1980", 20.0, (5.0, 38.0, 17.0, STEEL), (12.0, 40.0, 20.0, CHROMOLY), 0.5, True),
}

# ---------------------------------------------------------------- where steel meets wood and aluminium
WOOD, BIRCH = 34.5, 40.0                                    # pressing strength: spruce along the grain; block of birch plywood in any direction, own cautious value
BUSH = 16.0                                                 # mm, aluminium bushes glued into the block. They spread the force of each bolt on more wood
STRUT_LINE = dict(front=(0.9031, 0.4244), rear=(0.8995, 0.4370))               # direction of the struts seen from the front


def bolt_group(force, line, pin, spots, thick, strong) -> dict:
    """Bolts through a wooden block that take a force at a pin outside the group: each bolt gets its part, and more because the group is also turned."""
    q = np.array(spots, float)
    c = q.mean(0)
    f2 = np.array(line) * force * FACTOR * FIT
    d = np.array(pin, float) - c
    twist = d[0] * f2[1] - d[1] * f2[0]
    r = q - c
    each = f2 / len(q) + twist * np.stack([-r[:, 1], r[:, 0]], 1) / (r**2).sum()
    worst = float(np.linalg.norm(each, axis=1).max())
    return dict(worst=worst, used=worst / (BUSH * thick * strong), off=twist / np.linalg.norm(f2))


STRUT_BOLTS = dict(front=[(3363, 2173), (3363, 2237), (3487, 2173), (3487, 2237)], rear=[(3363, 2206), (3363, 2270), (3487, 2206), (3487, 2270)])


def wood() -> dict:
    """The steel plates on the wing beams: what the first drawing had, and the new way."""
    loads, out = bolt_loads(), {}
    for k, thick, z in (("front", 36.0, 2095), ("rear", 28.0, 2128)):
        n = loads["strut " + k][0]
        old = np.array(STRUT_LINE[k]) * n * FACTOR * FIT
        out["strut " + k] = dict(old=float(np.linalg.norm(old)) / (2 * 10 * thick * WOOD), **bolt_group(n, STRUT_LINE[k], (3345, z), STRUT_BOLTS[k], thick, BIRCH))
        root = loads["wing root " + k][0] * FACTOR * FIT
        out["root " + k] = dict(old=root / (2 * 10 * thick * WOOD), used=root / (thick * 60 * WOOD), pulled=0.4 * root / (2 * BUSH * thick * WOOD))      # pushed in: flat against the end plate, 60 mm high; pulled out (wing pushed down, 0.4 of the load): two bolts
    return out


ALU_TUBE = dict(front=(50.8, 1.65, 5), rear=(38.1, 1.65, 3))                     # outside, wall, AN5 bolts at each end


def strut_ends() -> dict:
    """The aluminium strut tubes at their steel ends."""
    out = {}
    for k, (d, w, n) in ALU_TUBE.items():
        need = bolt_loads()["strut " + k][0] * FACTOR * FIT
        area = math.pi * (d - w) * w
        side = lambda bolt_d, number: need / (2 * number * 1.5 * bolt_d * w * ALU)
        out[k] = dict(old=need / (4 * 1.5 * 11.0 * dict(front=2.0, rear=1.5)[k] * ALU), used=side(AN["AN5"], n), tube=need / (0.9 * (area - 2 * AN["AN5"] * w) * ALU))
    return out


@lru_cache(None)
def bolt_loads() -> dict:
    """what -> (hardest load in use, case), and for the check against lasting bend the same times its factor."""
    model = f.Model(f.tubes())
    names, _, info = f.forces(model, f.SIZES)
    out = {}
    for c in names:
        for (what, place), v in info[c]["bolts"].items():
            if place == "all":
                continue
            n = float(np.linalg.norm(v[:3]))
            if n > out.get(what, (0,))[0]:
                out[what] = (n, c, place)
    return out


def bolts(table=None) -> dict:
    loads = bolt_loads()
    return {k: dict(load=loads[w][0], case=loads[w][1], d=d, **bolt(loads[w][0], d, o, i, g, s)) for k, (w, d, o, i, g, s) in (table or NEW).items()}


# ---------------------------------------------------------------- seams: every tube end of the frame
def ends_of(model, sizes) -> list:
    """For every welded tube end: member, end, the tube it stands on, the angle between them."""
    at = {}
    for m, (g, a, b, _) in enumerate(model.members):
        at.setdefault(a, []).append((m, 0)); at.setdefault(b, []).append((m, 1))
    seams, out = set(model.seams), []
    def away(m, end):                                                          # unit vector from the joint into the tube
        _, a, b, _ = model.members[m]
        v = model.p[b] - model.p[a]
        return (v if end == 0 else -v) / np.linalg.norm(v)
    size = lambda m: f.section(*sizes[model.groups[m]])
    for m, end in model.seams:
        node = model.members[m][1 + end]
        u = away(m, end)
        others = [(k, e) for k, e in at[node] if k != m]
        if not others:
            continue
        through = [q for q in others if q not in seams]
        def rank(q):
            s = size(q[0])
            return (q in through, s["w"] * s["d"])
        inline = [q for q in others if q in seams and np.dot(u, away(*q)) < -0.94]
        base = max(through or others, key=rank)
        if not through and inline:
            out.append(dict(member=m, end=end, node=node, base=inline[0][0], angle=math.pi / 6, inline=True)); continue
        c = abs(float(np.dot(u, away(*base))))
        out.append(dict(member=m, end=end, node=node, base=base[0], angle=max(math.acos(min(1, c)), math.radians(20)), inline=False))
    return out


PLATES = [f.STRUT_FOOT, f.DAMPER_TOP, (1150, 275, 757), (1150, 565, 757), f.TAIL_HINGE, f.FRONT_LUG, f.REAR_LUG, f.TAIL_BAR]      # here the tubes end on thick steel plates or blocks, not on each other
TIRED = [((2.742, 0.470, 2.250), False), ((1.118, 0.478, 0.938), True)]            # m, both sides: foot of the rear wing brace on its post; the tube of the wheel arm on the lowest front post, which gets a plate only for this reason
SADDLES = (0.0, 1.2, 1.6, 2.0, 2.5, 3.2, 4.0, 4.8)                                  # mm, curved plates between the carrying tube and the tubes that stand on it


def _setup(model, sizes) -> dict:
    """Everything about the seams that does not depend on the load, as arrays."""
    q = ends_of(model, sizes)
    sec = lambda m: f.section(*sizes[model.groups[m]])
    get = lambda who, k: np.array([sec(x[who])[k] for x in q]) * 1000
    v = dict(list=q, m=np.array([x["member"] for x in q]), end=np.array([x["end"] for x in q]), node=np.array([x["node"] for x in q]), base=np.array([x["base"] for x in q]),
             d=get("member", "d"), wall=get("member", "w"), d0=get("base", "d"), t0=get("base", "w"), sin=np.array([math.sin(x["angle"]) for x in q]))
    v["base_end"] = np.array([0 if model.members[x["base"]][1] == x["node"] else 1 for x in q])
    v["base_a"], v["base_z"] = np.array([sec(x["base"])["a"] for x in q]) * 1e6, np.array([sec(x["base"])["z"] for x in q]) * 1e9
    spots = np.array([p for s in PLATES for p in (s, f.left(s))], float)
    x = model.p[v["node"]] * 1000
    v["plate"] = np.array([o["inline"] for o in q]) | (np.linalg.norm(x[:, None] - spots[None], axis=2).min(1) < 16)
    return v


def _parts(e, m, end):
    """Pull or push, shear, twist and bending of the chosen tube ends, for all cases: N and Nmm."""
    g = e[m[:, None], (6 * end)[:, None] + np.arange(6)]                       # ends, 6 parts, cases
    return g[:, 0], np.hypot(g[:, 1], g[:, 2]), np.abs(g[:, 3]) * 1000, np.hypot(g[:, 4], g[:, 5]) * 1000


def dents(v, e, extra) -> tuple:
    """How far the wall of the carrying tube is used, for each seam and case: from pull or push, and from bending."""
    n, _, _, b = _parts(e, v["m"], v["end"])
    n0, _, _, b0 = _parts(e, v["base"], v["base_end"])
    busy = np.minimum(1, FACTOR * (np.abs(n0) / v["base_a"][:, None] + b0 / v["base_z"][:, None] / f.PLASTIC) / (f.YIELD / 1e6))
    left = 1 - 0.3 * busy * (1 + busy)                                         # a tube that is pressed or bent hard itself gives way sooner
    soft = (v["t0"] ** 2 + extra ** 2)[:, None] * left
    beta, gamma = np.minimum(1, v["d"] / v["d0"])[:, None], (v["d0"] / 2 / v["t0"])[:, None]
    push = SOFT * f.YIELD / 1e6 * soft / v["sin"][:, None] * (2.8 + 14.2 * beta**2) * gamma**0.2
    turn = SOFT * f.YIELD / 1e6 * soft * v["d"][:, None] / v["sin"][:, None] * np.minimum(4.85 * np.sqrt(gamma) * beta, 2.7 / (1 - 0.81 * beta))
    skip = v["plate"][:, None]
    return np.where(skip, 0, FACTOR * np.abs(n) / push), np.where(skip, 0, FACTOR * b / turn)


def _mirror(model) -> np.ndarray:
    return np.array([int(np.argmin(np.linalg.norm(model.p - p * np.array([1, -1, 1]), axis=1))) for p in model.p])


@lru_cache(None)
def saddles(sizes=None) -> dict:
    """Smallest curved plates that keep every corner below its limit, with the same spread of forces that keeps every tube below its limit (settle in frame.py)."""
    sizes = dict(sizes) if sizes else f.SIZES                                  # give sizes as a tuple of pairs
    model = f.Model(f.tubes())
    _, load, info = f.forces(model, sizes)
    used, _, _, e = f.settle(model, sizes, load, ends=True)
    v, twin = _setup(model, sizes), _mirror(model)
    key = {(int(v["node"][k]), model.groups[v["m"][k]], model.groups[v["base"][k]]): k for k in range(len(v["m"]))}
    other = np.array([key.get((int(twin[n]), g, b), k) for (n, g, b), k in zip([(int(v["node"][k]), model.groups[v["m"][k]], model.groups[v["base"][k]]) for k in range(len(v["m"]))], range(len(v["m"])))])
    def worst(extra):
        n, b = dents(v, e, extra)
        w = (n + b).max(1)
        return np.maximum(w, w[other])                                         # left and right the same
    step = np.zeros(len(v["m"]), int)
    bare = worst(np.zeros(len(step)))
    while True:
        extra = np.array(SADDLES)[step]
        w = worst(extra)
        go = (w > 1) & (step < len(SADDLES) - 1)
        if not go.any():
            break
        step[go] += 1
    for k in range(len(step)):                                                 # fatigue.py: these corners would crack first after many flights, so their plates are one size thicker than one hard load asks for
        if any((extra[k] > 0 or bare) and np.linalg.norm(np.abs(model.p[v["node"][k]]) - np.array(q)) < 0.003 for q, bare in TIRED):
            step[k] += 1
    extra = np.array(SADDLES)[step]
    w = worst(extra)
    parts = shells(model, v, extra)
    legs = seam_legs(v, e)
    ends = []
    for k, q in enumerate(v["list"]):
        c = int(legs[k].argmax())
        ends.append(dict(group=model.groups[v["m"][k]], on=model.groups[v["base"][k]], place=(model.p[v["node"][k]] * 1000).round(1).tolist(), leg=float(legs[k, c]), case=list(info)[c]))
    return dict(model=model, tubes=float(used.max()), v=v, extra=extra, worst=w, bare=bare, parts=parts, kg=sum(q["kg"] for q in parts), legs=legs.max(1), ends=ends)


def shells(model, v, extra) -> list:
    """The curved plates as they are cut: around which tube, how far round, how long. Neighbours share one plate."""
    todo, out = {}, []
    for k in np.flatnonzero((extra > 0) & ~v["plate"]):
        todo.setdefault((int(v["node"][k]), int(v["base"][k])), []).append(int(k))
    for (n, b), ks in todo.items():
        a = model.p[model.members[b][2]] - model.p[model.members[b][1]]
        a = a / np.linalg.norm(a)
        ref = np.cross(a, (0, 0, 1.0) if abs(a[2]) < 0.9 else (1.0, 0, 0)); ref /= np.linalg.norm(ref)
        up = np.cross(ref, a)
        spans = []
        for k in ks:
            m, end = v["m"][k], v["end"][k]
            u = model.p[model.members[m][2 - end]] - model.p[n]
            u = u if end == 0 else -(model.p[n] - model.p[model.members[m][1]])
            c = math.degrees(math.atan2(u @ up, u @ ref)) % 360
            h = math.degrees(math.asin(min(1.0, v["d"][k] / v["d0"][k]))) + 12
            spans.append((c - h, c + h, float(extra[k]), float(v["d"][k] / v["sin"][k])))
        spans.sort()
        groups = [list(spans[0])]
        for s in spans[1:]:
            q = groups[-1]
            if s[0] < q[1] + 25:
                q[1], q[2], q[3] = max(q[1], s[1]), max(q[2], s[2]), max(q[3], s[3])
            else:
                groups.append(list(s))
        if len(groups) > 1 and groups[0][0] + 360 < groups[-1][1] + 25:        # closes over the start
            q = groups.pop(0)
            z = groups[-1]
            z[1], z[2], z[3] = max(z[1], q[1] + 360), max(z[2], q[2]), max(z[3], q[3])
        r = float(v["d0"][ks[0]]) / 2
        for lo, hi, t, long in groups:
            angle, mid = min(360.0, hi - lo), math.radians((lo + hi) / 2)
            long += 20
            out.append(dict(node=n, tube=model.groups[b], at=(model.p[n] * 1000).round(2).tolist(), along=a.round(5).tolist(), towards=(math.cos(mid) * ref + math.sin(mid) * up).round(5).tolist(),
                            angle=round(angle, 1), r=r, t=t, long=round(long, 1), kg=math.radians(angle) * (r + t / 2) * t * long * 7.85e-6))
    return out


def seam_legs(v, e) -> np.ndarray:
    """Leg of the corner seam that each tube end needs, mm, for every case. A tube cut at a slant has a longer seam."""
    n, s, t_, b = _parts(e, v["m"], v["end"])
    d, long = v["d"][:, None], (math.pi * v["d"] * (1 + 1 / v["sin"]) / 2)[:, None]
    line = np.hypot(np.abs(n) / long + b / (long * d / 4), s / (long / 2) + t_ / (math.pi * d**2 / 2)) * FACTOR             # N for each mm of seam at the breaking load
    return line / (0.6 * WIRE * THROAT)


# ---------------------------------------------------------------- engine mount: eight tubes from the four corners of the frame to the four rubber mounts
MOUNT = (0.75, 0.058)                                       # inches: outside, wall
MOUNT_OLD = [((955, s * a, za), (1090, s * b, zb)) for s in (1, -1) for a, za, b, zb in ((169.1, 1444.5, 361.5, 1590.7), (161.6, 1209.0, 361.3, 849.2), (158.3, 1407.5, 364.4, 850.6), (162.5, 1250.5, 367.5, 1585.2))]
# best of 210 layouts: from the upper rubber mounts one tube to each upper corner (they cross and are welded there), from the lower mounts one up and one down
MOUNT_ENDS = [((955, s * 150, za), (1101, s * k * b, zb)) for s in (1, -1) for za, k, b, zb in ((1430, 1, 379, 1604), (1430, -1, 379, 1604), (1230, 1, 379, 1604), (1230, 1, 372, 830))]


@lru_cache(None)
def mount_loads() -> dict:
    """Case -> force and moment about the origin of the drawing that engine and propeller put on the mount, in use."""
    names, _, info = f.forces(f.Model(f.tubes()), f.SIZES)
    loads = {c: info[c]["bolts"]["engine and propeller", "all"] for c in names if ("engine and propeller", "all") in info[c]["bolts"]}
    crash = np.array([-9 * 9.81 * 180 / FACTOR, 0, 0])
    return loads | {"crash, 9 G forward": np.hstack([crash, np.cross((0.70, 0, 1.33), crash)])}


def engine_mount(size=None, ends=None) -> dict:
    """The engine is one stiff body on eight tubes that only push or pull. Forces from all cases of the frame, and engine 9 G forward so that it stays on in a crash."""
    s = f.section(*(size or MOUNT))
    a, b = (np.array([q[k] for q in (ends or MOUNT_ENDS)], float) / 1000 for k in (0, 1))
    l = np.linalg.norm(b - a, axis=1)
    u = (b - a) / l[:, None]
    g = np.hstack([u, np.cross(a, u)]).T                                       # 6 balances, 8 tubes
    k = np.diag(s["a"] / l)
    if np.linalg.cond(g * np.array([1, 1, 1, 2, 2, 2])[:, None]) > 1e4:
        raise ValueError("these tubes cannot hold the engine in every direction")
    out = []
    for c, w in mount_loads().items():
        n = k @ g.T @ np.linalg.solve(g @ k @ g.T, w) * FACTOR                 # N, plus: pull
        fold = math.pi**2 * f.E * s["i"] * 1.5 / l**2                          # welded ends hold the tube, as in the frame
        crush = 1 / (1 / fold + 1 / (f.YIELD * s["a"]))
        q = np.where(n > 0, n / (f.STRONG * s["a"]), -n / crush)
        out.append((float(q.max()), c, float(np.abs(n).max())))
    top = max(out)
    return dict(used=top[0], case=top[1], force=max(q[2] for q in out), tubes_kg=float((l * s["a"] * 7850).sum()))


# ---------------------------------------------------------------- the big wheel arm
ARM = {"main tube": (2.5, 0.120), "sleeve": (2.75, 0.120), "brace": (1.75, 0.049), "hinge tube": (2.0, 0.095), "axle": (1.75, 0.219)}      # inches: outside, wall. The sleeve is cut lengthwise into two shells, welded on top and below the main tube, SHELL degrees wide each
SHELL = 120
SLEEVE = (1260, 1600)                   # from here to there, x in mm
# The axle is a part of its own: it slides into a collar on the arm, and a bolt across its inner end holds it. No seam where it bends most, and it can be changed after a hard hit
AXLE = dict(ends=(800, 1100), collar=((800, 828, 54.0), (828, 884, 64.0)), bolt=(812, 7.94), step=(985, 38.1, 19.05))       # y in mm: ends of the axle; from, to and outside diameter of the two steps of the collar; place and diameter of the bolt; from here on thinner for the bearings of the wheel, outside and bore
A_AXLE, MEET = (1680, 838, 370), 1580   # from MEET on the two tubes have grown together
HARD, HARD_YIELD = 1034e6, 910e6        # hardened steel, 150,000 psi: the axle. 125,000 until the harder landings of D-125
ARM_STRONG, ARM_YIELD = 750e6, 620e6    # the whole arm hardened to the same strength after welding, with 13 % taken off for the seams: own cautious value


def outer_section(sizes, sleeve: bool, both: bool) -> dict:
    """Main tube with its sleeve, and with the brace beside it where the two have grown together. z_up and z_side: resistance against bending over the height and sideways."""
    s = f.section(*sizes["main tube"])
    q, c = f.section(*sizes["sleeve"]), math.radians(SHELL)
    k = 1 if sleeve else 0
    a, up, side = s["a"] + k * q["a"] * c / math.pi, s["i"] + k * q["i"] * (c + math.sin(c)) / math.pi, s["i"] + k * q["i"] * (c - math.sin(c)) / math.pi
    r = (q if sleeve else s)["d"] / 2
    if not both:
        return dict(s, a=a, i=up, z=s["z"], z_up=up / r, z_side=side / r)     # z: for twist, only the main tube
    b = f.section(*sizes["brace"])
    wide = side + b["i"] + a * b["a"] / (a + b["a"]) * 0.036**2
    return dict(s, a=a + b["a"], i=up + b["i"], z=s["z"] + b["z"], z_up=(up + b["i"]) / r, z_side=wide / (r + 0.018))


def arm_model() -> list:
    """Nodes in mm, right side. Pieces without a name are stiff."""
    m0, m1, b0, b1 = (1163, 516, 711), (1652, 858.9, 388.5), (1152, 310, 719), (1648, 841.6, 391.2)
    at = lambda a, b, x: tuple(np.array(a) + (np.array(b) - a) * ((x - a[0]) / (b[0] - a[0])))
    main = [m0, *[at(m0, m1, x) for x in (SLEEVE[0], 1340, 1390, 1430, 1468, 1510, 1545, MEET)]]
    brace = at(b0, b1, MEET)
    knot = tuple((np.array(main[-1]) + brace) / 2)
    far = at(knot, A_AXLE, 1652)
    h = lambda y: (1150, y, 720)
    return [("hinge tube", h(281), h(310)), ("hinge tube", h(310), h(516)), ("hinge tube", h(516), h(559)), ("", h(310), b0), ("", h(516), m0), *[("main tube", a, b) for a, b in zip(main, main[1:])],
            ("", main[5], (1468, 768, 585)), ("brace", b0, brace), ("", brace, knot), ("", main[-1], knot), ("outer end", knot, far), ("", far, A_AXLE), ("axle", A_AXLE, (1680, 1050, 370))]


def to_arm(p, rise=0.0, force=False) -> np.ndarray:
    """A point (mm) or a force on the aircraft, seen in the drawing of the arm, which hangs lower than drawn."""
    a, o = f.t.arm_turn(rise), np.zeros(3) if force else np.array([1150.0, 0, 720.0])
    x, y, z = np.array(p, float) - o
    return np.array([x * math.cos(a) - z * math.sin(a), y, x * math.sin(a) + z * math.cos(a)]) + o


def arm_cases() -> dict:
    """Wheel force on the right arm, N, seen in the drawing of the arm: name -> (force, point, factor against lasting bend, wheel above parked), taken from the landing cases of the frame."""
    p, out = f.leg_peak(f.t.SINK) * f.LEG, {}
    hard = f.leg_peak() / f.leg_peak(f.t.SINK)
    def add(name, up, aft, side, axle=False, tilt=0.0, first=1.0, rise=f.PRESSED / 2):
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        hub = f.leg_points(rise)[0]
        out[name] = (to_arm((aft * c - up * s, side, up * c + aft * s), rise, True), tuple(to_arm((hub[0], 1050, hub[2] - (0 if axle else 1000 * f.t.ARM_HUB[1])), rise)), first, rise)
    add("hard landing", p, 0, 0, first=hard, rise=f.PRESSED)
    add("hard landing, wheel spins up", p, 0.25 * p, 0, first=hard, rise=f.PRESSED)
    add("hard landing, tail low, spin up", p, 0.25 * p, 0, tilt=12, first=hard, rise=f.PRESSED)
    for n, s in (("pushed in", -1.0), ("pushed out", 1.0)):
        add("drifting, " + n, 0.65 * p, 0, s * f.LEG)
    add("wheel hits a rock", 3.0 * f.LEG, 1.5 * f.LEG, 0, True, rise=0.0)
    add("sideways slide", 1.33 * f.LEG, 0, f.LEG)
    add("sideways slide, other way", 1.33 * f.LEG, 0, -0.66 * f.LEG)
    add("full brakes", 1.33 * f.LEG, 0.8 * 1.33 * f.LEG, 0)
    return out


def arm_ends(sizes=None, cases=None) -> tuple:
    """Forces at both ends of every tube of the wheel arm. cases: name -> (force, point, ...). Returns the tubes as (group, first joint, last joint, section, turning matrix)
    and for each case the 12 end forces of each tube, N and Nm, along and across the tube."""
    from . import b3s
    sizes, cases, E, S = sizes or ARM, cases or arm_cases(), 205e9, 79e9
    nodes, ends = [], []
    def node(p):
        for i, q in enumerate(nodes):
            if math.dist(p, q) < 0.5:
                return i
        nodes.append(p); return len(nodes) - 1
    for g, a, b in arm_model():
        ends.append((g, node(a), node(b)))
    n = 6 * len(nodes)
    k, keep, tubes = np.zeros((n, n)), [], []
    for g, a, b in ends:
        q = f.section(*sizes["main tube" if g == "outer end" else g]) if g else None
        if g in ("main tube", "outer end"):
            q = outer_section(sizes, nodes[a][0] >= SLEEVE[0], g == "outer end")
        km, rot, l = b3s.beam_matrix(np.array(nodes[a], float) / 1000, np.array(nodes[b], float) / 1000, E, S, *((q["a"], q["i"], 2 * q["i"]) if g else (2e-3, 4e-6, 8e-6)))
        dof = [*range(6 * a, 6 * a + 6), *range(6 * b, 6 * b + 6)]
        k[np.ix_(dof, dof)] += rot.T @ km @ rot
        if g:
            keep.append((dof, km @ rot)); tubes.append((g, nodes[a], nodes[b], q, rot[:3, :3]))
    ha, hb, eye, hub = node((1150, 281, 720)), node((1150, 559, 720)), node((1468, 768, 585)), node((1680, 1050, 370))
    fixed = [6 * i + j for i in (ha, hb) for j in (0, 2)] + [6 * ha + 1]
    free = np.setdiff1d(np.arange(n), fixed)
    load = np.zeros((n, len(cases)))
    for c, (w, p, *more) in enumerate(cases.values()):
        top, low = to_arm(f.DAMPER_TOP, more[1] if len(more) > 1 else 0.0), np.array(nodes[eye], float)
        top[1] = low[1]
        u = (top - low) / np.linalg.norm(top - low)
        load[6 * hub:6 * hub + 3, c] += w
        load[6 * hub + 3:6 * hub + 6, c] += np.cross((np.array(p, float) - nodes[hub]) / 1000, w)
        turn = lambda at, force: np.cross((np.array(at, float) - nodes[ha]) / 1000, force)[1]
        load[6 * eye:6 * eye + 3, c] -= turn(p, w) / turn(nodes[eye], u) * u
    d = np.zeros_like(load)
    d[free] = np.linalg.solve(k[np.ix_(free, free)], load[free])
    return tubes, np.array([m @ d[dof] for dof, m in keep])


def arm(sizes=None) -> dict:
    """Highest share of the strength used by each tube of the wheel arm, its weight, and the seam each end needs."""
    sizes, cases = sizes or ARM, arm_cases()
    tubes, forces = arm_ends(sizes, cases)
    out, legs, worst, kg = {}, 0.0, {}, 0.0
    for (g, a, b, s, axes), part in zip(tubes, forces):
        kg += s["a"] * math.dist(a, b) / 1000 * 7850 * (0.7 if g == "outer end" else 1)       # the outer end is partly cut away where tubes meet
        for c, (name, (_, _, first, *_)) in enumerate(cases.items()):
            for side, z in enumerate((part[:6, c], part[6:, c])):
                m, shear = math.hypot(z[4], z[5]), math.hypot(z[1], z[2])
                pull = abs(z[0]) / s["a"] + m / s["z"] / f.PLASTIC
                if "z_up" in s:                                                # split the bending: about the level line across the tube, and the rest
                    turn_ = axes[1] * z[4] + axes[2] * z[5]
                    level = np.cross(axes[0], (0, 0, 1.0)); level /= np.linalg.norm(level)
                    up_ = abs(turn_ @ level); side_ = math.sqrt(max(0, m**2 - up_**2))
                    pull = abs(z[0]) / s["a"] + (up_ / s["z_up"] + side_ / s["z_side"]) / f.PLASTIC
                twist = abs(z[3]) / 2 / s["z"]                                 # bending is highest at the top and bottom, shear from the side at half height: two places, two checks
                v = max(math.hypot(pull, math.sqrt(3) * twist), math.hypot(abs(z[0]) / s["a"], math.sqrt(3) * (twist + 2 * shear / s["a"])))
                v = max(v * FACTOR / (HARD if g == "axle" else ARM_STRONG), v * first / (HARD_YIELD if g == "axle" else ARM_YIELD))
                if v > out.get(g, 0):
                    out[g], worst[g] = v, (name, round(float((a, b)[side][0])))
                line = np.hypot(abs(z[0]) / (math.pi * s["d"]) + m / (math.pi * s["d"] ** 2 / 4), shear / (math.pi * s["d"] / 2) + abs(z[3]) / (math.pi * s["d"] ** 2 / 2)) / 1000
                if (g == "brace" and side == 0) or (g == "main tube" and side == 0 and a[0] < 1200):
                    legs = max(legs, line * FACTOR / (0.6 * WIRE * THROAT))
    return dict(used=out, case=worst, kg=kg, leg=legs)


def axle(ends=None) -> dict:
    """The fit between axle and collar. A stiff bar in a longer hole presses hardest at the two ends of the hole; the pressure is taken to change in a straight line between them."""
    s, (first, *_, last) = f.section(*ARM["axle"]), AXLE["collar"]
    face, inner = last[1] / 1000, (ends or first[0]) / 1000
    length, d = face - inner, s["d"]
    press, side = 0.0, 0.0
    for w, p, *_ in arm_cases().values():
        m = np.cross(np.array(p, float) / 1000 - (1.680, face, 0.370), w)
        press = max(press, (4 * math.hypot(w[0], w[2]) * length + 6 * math.hypot(m[0], m[2])) / length**2 / d)
        side = max(side, abs(w[1]))
    wall = (first[2] / 1000 - d) / 2
    bolt = math.pi * (AXLE["bolt"][1] / 1000) ** 2 / 4
    kg = 7850 * (s["a"] * (AXLE["ends"][1] - AXLE["ends"][0]) / 1000 + sum(math.pi / 4 * ((o / 1000) ** 2 - d**2) * (b - a) / 1000 for a, b, o in AXLE["collar"]))
    return dict(press=press / 1e6, press_used=press * FACTOR / ARM_YIELD, collar=press * d / 2 / wall * FACTOR / ARM_STRONG, bolt=side * FACTOR / (2 * bolt * 0.6 * HARD), kg=kg)


if __name__ == "__main__":
    old = bolts(OLD)
    for k, q in bolts().items():
        print(f"{k:32s} {q['load'] / 1000:5.1f} kN  {q['d']:4.1f} mm  shear {100 * q['shear']:4.0f}  plates {100 * q['plates']:4.0f}  middle {100 * q['middle']:4.0f}  bolt bends {100 * q['bends']:4.0f} %   before {100 * old[k]['worst'] if k in old else 0:4.0f} %   {q['case']}")
    print("wood", wood()); print("strut ends", strut_ends()); print("arm", arm())
    s = saddles()
    print(int((s["extra"] > 0).sum()), "tube ends,", len(s["parts"]), "plates", round(s["kg"], 2), "kg, corners up to", s["worst"].max(), "without plates", s["bare"].max(), int((s["bare"] > 1).sum()), "seams", np.percentile(s["legs"], (50, 90, 100)))
