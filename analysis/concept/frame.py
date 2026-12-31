"""The welded steel frame of B3: every tube, 41 load cases, stresses, buckling and tube sizes. A first sizing with beam theory.

It is meant to show an aircraft engineer where to start. It does not replace their calculation, and not the load test of a real frame.

Axes as in land.py, but in metres from the nose: x aft, y right, z up. All joints are welded and stiff. The masses of the aircraft
push back on the frame, so each case is in balance (inertia relief). Material: 4130 steel tube, normalized, as sold for aircraft.
"""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import b3s, land as b2, tailwheel as tw, tough as t
from .core import G

E, SHEAR, RHO = 205e9, 79e9, 7850.0
STRONG = 552e6            # Pa allowed at break next to a weld: 80,000 psi, the value of the old US handbook ANC-5 for welded 4130. The tube itself has 655
YIELD = 517e6             # 75,000 psi
PLASTIC = 1.15            # a round tube bends further than the elastic sum says. Theory: 1.27, used for the first check only
FULL_HINGE = 1.27
FIXITY = 1.5              # tube ends held by their neighbours. 1 is a hinge, ANC-5 allows 2 for welded frames
FACTOR = 1.5
M = 940.0
MADE = 1.18               # lugs, bushes and weld metal 7.7 kg after the check of the joints, with the long flat seams of fatigue.py, corner plates 5.9 kg: see joints.py

# tubes to buy, inches: outer diameter -> walls, from the list of a large aircraft supplier (Aircraft Spruce, 4130 round seamless, seen 24 December 2026)
STOCK = {0.625: (.028, .035, .049, .058, .065), 0.75: (.028, .035, .049, .058, .065), 0.875: (.035, .049, .058, .065, .083, .095), 1.0: (.028, .035, .049, .058, .065, .083, .095),
         1.125: (.035, .049, .058, .065, .095), 1.25: (.035, .049, .058, .065, .083, .095, .120), 1.5: (.035, .049, .058, .065, .083)}
INCH = 0.0254
# the largest diameter that fits between the parts around it, where that is less than half an inch more than drawn
ROOM = {"low cabin": 1.25, "low bags": 1.25, "top cabin": 1.0, "top bags": 1.0, "tail end": 0.875, "tail tip": 0.875, "tail brace": 0.875, "roof brace": 0.875, "roof brace back": 0.625, "belt front": 1.125, "top screen": 1.125, "screen post in": 1.0, "screen rung": 1.0, "corner brace": 0.75, "corner foot": 0.75, "cross top 1450": 1.25, "cross top 1935": 1.25,
        "wing post": 1.125, "wing brace": 1.0, "tail post": 1.25, "strut foot": 0.875}

# ---------------------------------------------------------------- geometry of the drawing: the long tubes on the right side, mm
FLOOR = 786                # height of the tubes under the floor. 4 mm higher than first drawn, so that thicker tubes clear the belly skin
SIDE = 429.5               # and 3.5 mm further in, so that the foot steps still slide into their sockets
LOW = [(1118, 372, 830), (1450, SIDE, FLOOR), (1935, SIDE, FLOOR), (2770, SIDE, FLOOR), (3100, SIDE, FLOOR), (3600, 326, FLOOR), (4100, 247.9, 944), (4600, 158.9, 1100), (5150, 119.2, 1273), (5780, 97.9, 1311.4), (6490, 66, 1520), (6680, 60, 1512), (6846, 20, 1492)]
TOP = [(1118, 379, 1604), (1450, 431.8, 1615.4), (1935, 442.7, 2036.9), (1980, 445.2, 2076), (3100, 445.2, 2076), (3600, 343.9, 1955), (4100, 245.1, 1827.5), (4600, 144.6, 1696), (5150, 109, 1674), (5780, 88.2, 1648.2), (6490, 64.5, 1593), (6610, 58.8, 1590), (6846, 20, 1584)]
SILL = [(1118, 478, 938), (1450, 538, 925), (3100, 538, 925), (3600, 426, 925)]
BELT = [(1118, 487.3, 1495.7), (1450, 538, 1551.7), (1935, 538, 1573.6), (2770, 538, 1586.1), (3100, 538, 1586.1), (3600, 432, 1526.7)]
LINES = dict(L=LOW, U=TOP, C=SILL, M=BELT)
FRONT_LUG, REAR_LUG, STRUT_FOOT = (2101, 505, 2254.2), (2742, 505, 2254.2), (1914, 612, 898)
STRUT_TOP = dict(front=(2101, 3345.8, 2182.6), rear=(2742, 3345, 2215.6))
DAMPER_TOP, HINGE = (1450, 764, 1045), ((1150, 275, 720), (1150, 565, 720))
def leg_points(rise=0.0) -> tuple:
    """Axle and lower damper eye, mm, with the wheel `rise` metres above its parked place."""
    a, e = t.on_arm(t.ARM_HUB, rise), t.on_arm(t.ARM_EYE, rise)
    return (1000 * a[0], 1000, 1000 * a[1]), (1000 * e[0], 764, 1000 * e[1])
AXLE, DAMPER_LOW = leg_points()
PRESSED = 0.12                # m, how far the wheel stands above its parked place at the highest force of a hard landing
EARLY = 0.99                  # part of that force that comes at once, before the wheel is pressed up
GROUND = t.GROUND
TAIL_HINGE, TAIL_BAR = (5880, 89.5, 1478), (6104, 0, 1628)                       # hinge of the tail wheel leg, and the tube across above its damper


def on(line: str, x: float) -> tuple:
    p = LINES[line]
    for a, b in zip(p, p[1:]):
        if a[0] <= x <= b[0]:
            f = (x - a[0]) / (b[0] - a[0])
            return tuple(a[i] + f * (b[i] - a[i]) for i in range(3))
    raise ValueError(f"{line} has no point at x = {x}")


def left(p) -> tuple:
    return (p[0], -p[1], p[2])


def tubes(old: bool = False) -> list:
    """(group, points in mm, drawn diameter in inches, new). Tubes of one group get one size. old: the frame as first drawn, without the new tubes."""
    out = []
    def add(group, *pts, d=0.75, both=True, new=False):
        if new and old:
            return
        out.append((group, [tuple(map(float, p)) for p in pts], d, new))
        if both:
            out.append((group, [left(tuple(map(float, p))) for p in pts], d, new))
    N = on
    # windscreen: beside each post runs a second one, 90 mm further in, tied to it by two short pieces and to the tubes across by a small brace in each corner.
    # They replace two slanted tubes that crossed the view (owner's wish)
    A, B = np.array(N("U", 1450)), np.array(N("U", 1935))
    pillar = lambda u, gap=0: tuple(np.round(A + (B - A) * u - (0, gap, 0), 2))
    RUNG, INNER = (1 / 3, 2 / 3), 90
    TOP_IN, LOW_IN = (1935, 190, B[2]), (1450, 180, A[2])
    for line, name in (("L", "low"), ("U", "top")):
        cuts = [("front", 1118, 1450), ("screen", 1450, 1935), ("cabin", 1935, 3100), ("bags", 3100, 3600), ("tail", 3600, 5780)]
        for part, a, b in cuts:
            if part == "screen" and name == "top" and not old:
                add("top screen", *[pillar(u) for u in (0, *RUNG, 1)], d=1.0); add("screen post in", *[pillar(u, INNER) for u in (0, .17, *RUNG, .80, 1)], d=1.0, new=True)
                for u in RUNG:
                    add("screen rung", pillar(u), pillar(u, INNER), new=True)
                add("corner brace", pillar(.80, INNER), TOP_IN, d=0.625, new=True); add("corner foot", pillar(.17, INNER), LOW_IN, d=0.625, new=True)
                continue
            add(f"{name} {part}", *[N(line, x) for x in sorted({a, b, *[p[0] for p in LINES[line] if a < p[0] < b]})], d=1.0)
    add("tail end", N("L", 5780), N("L", 6490), N("L", 6680), N("L", 6846), d=0.625); add("tail end", N("U", 5780), N("U", 6490), d=0.625); add("tail tip", N("U", 6490), N("U", 6610), N("U", 6846), d=0.5)
    add("sill front", N("C", 1118), N("C", 1450), d=1.0); add("sill cabin", N("C", 1450), N("C", 3100), d=1.0); add("sill bags", N("C", 3100), N("C", 3600), d=1.0)
    add("belt front", N("M", 1118), N("M", 1450), N("M", 1935)); add("belt back", N("M", 2770), N("M", 3100), N("M", 3600))
    for x in (1118, 1450, 1935, 2770, 3100, 3600):
        add(f"upright low {x}", N("L", x), N("C", x)); add(f"upright {x}", N("C", x), N("M", x)); add(f"upright top {x}", N("M", x), N("U", x))
    add("side brace 1", N("C", 1118), N("M", 1450), d=0.625); add("side brace 2", N("C", 1450), N("M", 1935), d=0.625); add("door brace", N("C", 2770), N("M", 3100)); add("side brace 3", N("C", 3100), N("M", 3600), d=0.625)
    add("side brace 4", N("U", 3100), N("M", 3600), d=0.625); add("sill brace 1", N("L", 1935), N("C", 1450), d=0.625); add("sill brace 2", N("L", 2770), N("C", 1935), d=0.625) if old else None
    add("sill brace 2", N("L", 1935), N("C", 2388), N("L", 2770), d=0.625, new=True)          # point up, so that they pass over the sockets of the foot step
    for i, (a, b) in enumerate(((3600, 4100), (4100, 4600), (4600, 5150), (5150, 5780))):
        add(f"tail side brace {i + 1}", N("LU"[(i + 1) % 2], a), N("UL"[(i + 1) % 2], b), d=0.625)
    bar = 6150 if old else TAIL_BAR[0]                                       # the tube across that holds the damper of the tail wheel
    for x in (4100, 4600, 5150, 5780, *((5880,) if old else ()), bar, 6490, 6680):
        add("tail upright", N("L", x), N("U", x), d=0.625)
    for a, b in (*(((5880, bar),) if old else ()), (bar, 6490), (6490, 6610)):
        add("tail brace", N("L", a), N("U", b), d=0.5)
    if not old:                                                                # four tubes meet at each end of the tail wheel hinge
        for q in (N("L", 5780), N("U", 5780), N("L", bar), N("U", bar)):
            add("hinge brace", TAIL_HINGE, q, d=0.625, new=True)
    add("tail brace", N("U", 6680), N("L", 6846), d=0.5)
    # wing: posts, braces and the two tubes across
    F, R = (2101, 470, 2250), (2742, 470, 2250)
    add("wing post", N("U", 2101), F, d=0.875); add("wing post", N("U", 2742), R, d=0.875)
    add("wing brace", N("U", 1935), F, d=0.625); add("wing brace", F, R, d=0.625); add("wing brace", N("U", 3100), R, d=0.625)
    for name, p, lug in (("front", F, FRONT_LUG), ("rear", R, REAR_LUG)):
        add("wing cross " + name, lug, p, d=1.25); add("wing cross " + name, p, left(p), d=1.25, both=False)
    # wheel arm fittings: the two lugs of each arm hang below the frame
    I, O = HINGE
    if old:
        Iu, Ou = (1150, 275, 800), (1150, 565, 752)
        add("arm lug", Iu, I, d=1.5); add("arm lug", Ou, O, d=1.5)
    else:
        Iu, Ou = (1150, 275, 757), (1150, 565, 757)          # the tubes reach down along the lug plates, so the plates stay short
    if old:
        P = (1450, 720, 1010)
        add("arm tube", N("L", 1150), Ou, d=0.875); add("arm tube", N("C", 1150), Ou, d=0.875); add("arm tube", Iu, N("L", 1150), d=0.875)
        add("damper post", (1450, 538, 1010), P, d=1.25); add("damper post", P, DAMPER_TOP, d=1.5); add("damper brace", (1450, 500, 872), P, d=1.0)
        add("strut foot", STRUT_FOOT, N("C", 1914), d=1.5)
    else:      # every tube now ends in a corner of the frame, so that it is pulled or pushed and hardly bent
        P = DAMPER_TOP
        add("arm tube", N("L", 1118), Ou, d=0.875, new=True); add("arm tube", N("C", 1118), Ou, d=0.875, new=True); add("arm tube in", Iu, N("L", 1118), d=0.875, new=True)
        add("arm tie in", Iu, N("L", 1450), d=0.875, new=True); add("arm tie out", Ou, N("L", 1450), d=0.875, new=True)
        add("arm post", Iu, (1118, 275, 830), d=0.75, new=True); add("firewall post", (1118, 275, 830), N("M", 1118), d=0.75, new=True)
        add("damper strut up", N("M", 1450), P, d=1.125, new=True); add("damper strut low", N("L", 1450), P, d=1.0, new=True)
        add("damper post", N("C", 1450), P, d=0.875, new=True); add("damper strut fore", N("C", 1118), P, d=0.875, new=True)
        add("strut foot", STRUT_FOOT, N("C", 1850), d=0.875, new=True); add("strut foot", STRUT_FOOT, N("C", 1990), d=0.875, new=True); add("strut tie", STRUT_FOOT, N("L", 1935), d=0.875, new=True)
        add("firewall brace", N("L", 1118), left(N("U", 1118)), both=False, new=True)
        add("cross mid 1450", N("M", 1402), left(N("M", 1402)), both=False, new=True)          # just in front of the instruments
        add("roof brace back", N("U", 3100), left(N("U", 3600)), d=0.625, both=False, new=True)          # none over the antenna: it needs a free view of the sky
    for x in (1118, 1450, 1935, 2770, 3100, 3600):
        add(f"cross low {x}", N("L", x), left(N("L", x)), both=False)
    for x in (1118, 1450, 1935, 2770, 3100, 3600):
        inner = {1450: [pillar(0, INNER), LOW_IN], 1935: [pillar(1, INNER), TOP_IN]}.get(x, []) if not old else []
        add(f"cross top {x}", N("U", x), *inner, *[left(q) for q in inner[::-1]], left(N("U", x)), both=False)
    for x in (4100, 4600, 5150, 5780):
        add("tail cross", N("L", x), left(N("L", x)), d=0.625, both=False); add("tail cross", N("U", x), left(N("U", x)), d=0.625, both=False)
    if old:
        add("tail cross", N("U", 6150), left(N("U", 6150)), d=0.625, both=False)
    else:
        add("tail wheel bar", N("U", bar), TAIL_BAR, left(N("U", bar)), d=1.25, both=False, new=True)
    add("cross firewall", N("M", 1118), left(N("M", 1118)), both=False)
    for i, (a, b) in enumerate(((1118, 1450), (1450, 1935), (1935, 2770), (3100, 3600), (3600, 4100), (4100, 4600), (4600, 5150), (5150, 5780))):
        s = 1 if i % 2 else -1
        p, q = N("L", a), left(N("L", b))
        add(("floor brace back" if a == 3100 else "floor brace") if a < 3600 else "tail cross brace", p if s > 0 else left(p), q if s > 0 else left(q), d=0.625, both=False)
    for i, (a, b) in enumerate(((1980, 2770), (3600, 4100), (4100, 4600), (4600, 5150), (5150, 5780))):
        s = 1 if i % 2 else -1
        p, q = N("U", a), left(N("U", b))
        add("roof brace" if a < 3600 else "tail cross brace", p if s > 0 else left(p), q if s > 0 else left(q), d=0.625, both=False)
    # tail post with the fin on it, tail feet
    post = lambda z: (6843 - (z - 1754) * 72 / 1336, 0, z)
    add("tail post", post(1400), post(1488), post(1584), post(1702), d=1.0, both=False); add("fin post", post(1702), post(2300), post(3050), d=1.0, both=False)
    for z, line in ((1488, "L"), (1584, "U")):
        add("tail tip", N(line, 6846), post(z), d=0.625)
    add("tail foot", post(1400), N("L", 6680), d=0.5)
    # seats, belts, parachute, four points under the floor
    for x in (1992, 2388):
        add("seat bar", (x, SIDE, FLOOR), (x, -SIDE, FLOOR), d=0.625, both=False)
    add("chute bar", N("L", 3390), left(N("L", 3390)), d=0.625, both=False); add("belt bar", N("M", 2770), left(N("M", 2770)), both=False)
    for x, back in ((1560, 1450), (3150, 3100)):
        S = (x, 330, FLOOR)
        if old or x < 2000:
            add("strong point tie", S, N("L", x)); add("strong point tie", S, (back, 330, FLOOR))
        else:
            add("rear point tie", S, N("L", 3100), new=True); add("rear point tie", S, N("C", 3100), new=True); add("rear point tie", S, N("L", 3600), new=True)
    return out


JOINTS = [(1992, 118, FLOOR), (1992, 427, FLOOR), (2388, 118, FLOOR), (2388, 427, FLOOR), (3390, 112, FLOOR), (3600, 112, FLOOR), (2770, 260, 1586.1),
          # places where two tubes cross at the same height. One runs on, the other is cut there and welded to it on both sides
          (1118, -274.2, 1495.7), (1118, 299.0, 905.3), (1506.1, 330, FLOOR), (1992.2, -370.7, FLOOR), (2387.7, 36.2, FLOOR), (3390, -8.8, FLOOR), (3390, 327.9, FLOOR)]


# ---------------------------------------------------------------- beam model
class Model:
    def __init__(self, tube_list, near=14.0):
        self.x, self.members = [], []
        ends = [p for _, pts, _, _ in tube_list for p in pts]
        ids = {}
        def node(p):
            for i, q in enumerate(self.x):
                if math.dist(p, q) < near:
                    return i
            self.x.append(p)
            return len(self.x) - 1
        for p in ends:
            ids[p] = node(p)
        for p in JOINTS:                                # places on a tube where something is bolted on
            node(p); node(left(p))
        self.seams = []                                                        # (member, end 0 or 1): where a tube ends and is welded to its neighbours. In between it runs on
        for g, pts, d, new in tube_list:
            begin = len(self.members)
            for a, b in zip(pts, pts[1:]):
                a, b = ids[a], ids[b]
                if a == b:
                    continue
                pa, pb = np.array(self.x[a]), np.array(self.x[b])
                u = pb - pa
                l = np.linalg.norm(u)
                hit = [(0, a), (l, b)]
                for i, q in enumerate(self.x):          # a tube is cut where another one is welded to it
                    if i in (a, b):
                        continue
                    s = float(np.dot(np.array(q) - pa, u)) / l
                    if near < s < l - near and np.linalg.norm(pa + u * s / l - np.array(q)) < near:
                        hit.append((s, i))
                hit.sort()
                self.members += [(g, i, j, d) for (_, i), (_, j) in zip(hit, hit[1:])]
            if len(self.members) > begin:
                self.seams += [(begin, 0), (len(self.members) - 1, 1)]
        self.p = np.array(self.x) / 1000
        self.n = len(self.x)
        self.dofs = np.array([[*range(6 * a, 6 * a + 6), *range(6 * b, 6 * b + 6)] for _, a, b, _ in self.members])
        self.groups = [m[0] for m in self.members]
        self.length = np.array([np.linalg.norm(self.p[b] - self.p[a]) for _, a, b, _ in self.members])

    def near(self, p) -> int:
        d = np.linalg.norm(self.p - np.array(p, float) / 1000, axis=1)
        i = int(np.argmin(d))
        if d[i] > 0.04:
            raise ValueError(f"no joint near {p}: {d[i]:.3f} m away")
        return i

    def stiffness(self, sizes, soft=None):
        """soft: for each member the part of its bending stiffness that is left once its ends begin to give."""
        if not hasattr(self, "unit"):                                          # stiffness of each member for area 1 and for bending 1, once
            pull, bend = [], []
            for g, a, b, _ in self.members:
                k1, r, _ = b3s.beam_matrix(self.p[a], self.p[b], E, SHEAR, 1.0, 0.0, 0.0)
                k2, r, _ = b3s.beam_matrix(self.p[a], self.p[b], E, SHEAR, 0.0, 1.0, 2.0)
                pull.append((k1 @ r, r.T @ k1 @ r)); bend.append((k2 @ r, r.T @ k2 @ r))
            self.unit = [np.array(q) for part in (pull, bend) for q in zip(*part)]
            self.where = (self.dofs[:, :, None] * 6 * self.n + self.dofs[:, None, :]).ravel()
        ss = [section(*sizes[g]) for g in self.groups]
        area = np.array([s["a"] for s in ss])[:, None, None]
        i = (np.array([s["i"] for s in ss]) * (1.0 if soft is None else soft))[:, None, None]
        k = np.bincount(self.where, (area * self.unit[1] + i * self.unit[3]).ravel(), 36 * self.n**2).reshape(6 * self.n, -1)
        return k, area * self.unit[0] + i * self.unit[2]

    def weight(self, sizes) -> float:
        return float(sum(section(*sizes[g])["a"] * l * RHO for g, l in zip(self.groups, self.length)))


@lru_cache(None)
def section(d, w) -> dict:
    d, w = d * INCH, w * INCH
    a, i = math.pi / 4 * (d**2 - (d - 2 * w) ** 2), math.pi / 64 * (d**4 - (d - 2 * w) ** 4)
    return dict(a=a, i=i, z=i / (d / 2), rho=math.sqrt(i / a), d=d, w=w)


def push_limit(s, l) -> float:
    """Newton per m2 at which a tube of length l folds: Johnson's curve for short ones, Euler's for long ones."""
    slender = l / s["rho"] / math.sqrt(FIXITY)
    if slender < math.pi * math.sqrt(2 * E / YIELD):
        return min(STRONG, YIELD * (1 - YIELD * slender**2 / (4 * math.pi**2 * E)))
    return math.pi**2 * E / slender**2


def yields(s, axial, bend) -> float:
    """1.0: at the hardest load expected in use, a joint begins to bend for good through its whole section. Corners may give a little before that."""
    return abs(axial) / s["a"] / YIELD + bend / s["z"] / FULL_HINGE / YIELD


def used(s, l, axial, bend, factor=FACTOR) -> float:
    """1.0: the tube breaks or folds at the planned breaking load. axial: pull is positive."""
    b = bend / s["z"] / PLASTIC / STRONG
    if axial >= 0:
        return factor * (axial / s["a"] / STRONG + b)
    return factor * (-axial / s["a"] / min(STRONG, push_limit(s, l)) + b)


# ---------------------------------------------------------------- the aircraft as weights that hang on the frame
LEGS = 75.0               # kg, wheels, arms and dampers
WEIGHTS = [               # kg, centre (x, y, z in m), joints that carry it. Own estimates from the weight list in tough.py
    ("engine and propeller", 180.0, (0.62, 0, 1.32), [on("L", 1118), on("U", 1118)]),
    ("dashboard and electrics", 30.0, (1.40, 0, 1.40), [on("M", 1118), on("M", 1450), on("U", 1450)]),
    ("bags", 40.0, (3.20, 0, 1.05), [on("L", 3100), on("L", 3600)]),
    ("parachute", 24.1, (3.53, 0, 1.10), [(3390, 112, FLOOR), (3600, 112, FLOOR)]),
    ("tailplane", 20.0, (6.70, 0, 1.69), [on("U", 6490), (6845.8, 0, 1702)]),
    ("fin and rudder", 12.0, (6.70, 0, 2.30), [on("U", 5780), on("U", 6490), on("L", 6490), (6845.8, 0, 1702)]),     # its wires pass the side load to the tailplane struts
    ("tail wheel", 9.0, (6.25, 0, 1.30), [TAIL_HINGE, on("L", TAIL_BAR[0])]),
]
PEOPLE = [("pilot", 90.0, (2.25, -0.27, 1.10), -1), ("passenger", 50.0, (2.25, 0.27, 1.10), 1)]
SEAT = [(1992, 118, FLOOR), (1992, 427, FLOOR), (2388, 118, FLOOR), (2388, 427, FLOOR)]
WING_KG, FUEL_KG = 115.0, 65.0
WING_POINTS = [(0.30, 1.40), (0.40, 2.90), (0.30, 4.70)]                      # share of the half wing, metres from the middle
PANELS = [on(k, x) for k in "LMU" for x in (1935, 3100, 3600) if (k, x) != ("M", 1935)]
LIFT_Y = 2.73


def cross(r):
    return np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])


class Loads:
    """Forces on the joints. Every force also counts with its lever arm."""
    def __init__(self, model):
        self.m, self.f = model, np.zeros(6 * model.n)
        self.sum, self.turn = np.zeros(3), np.zeros(3)                         # total force, and moment about the origin
        self.log = {}                                                          # (what, place) -> force that goes through that bolt or group of bolts, for joints.py

    def note(self, what, place, force):
        if what:
            self.log[what, place] = self.log.get((what, place), 0) + np.array(force, float)

    def at(self, joint, point, force, what=None):
        self.note(what, 1 if point[1] > 0 else -1, force)
        i, force = self.m.near(joint), np.array(force, float)
        arm = np.array(point, float) - self.m.p[i]
        self.f[6 * i:6 * i + 3] += force
        self.f[6 * i + 3:6 * i + 6] += np.cross(arm, force)
        self.sum += force
        self.turn += np.cross(np.array(point, float), force)

    def shared(self, joints, point, force, moment=(0, 0, 0), what=None):
        """The same force and moment, carried by several joints with the smallest forces that do it."""
        ids = [self.m.near(j) for j in joints]
        a = np.vstack([np.hstack([np.eye(3)] * len(ids)), np.hstack([cross(self.m.p[i] - np.array(point, float)) for i in ids])])
        q = (np.linalg.pinv(a) @ np.hstack([force, moment])).reshape(-1, 3)
        if np.abs(a @ q.ravel() - np.hstack([force, moment])).max() > 1:
            raise ValueError("these joints cannot carry this load")
        for i, v, j in zip(ids, q, joints):
            self.f[6 * i:6 * i + 3] += v
            self.note(what, tuple(j), v)
        self.note(what, "all", np.hstack([force, np.cross(np.array(point, float), force) + np.array(moment, float)]))
        self.sum += np.array(force, float)
        self.turn += np.cross(np.array(point, float), force) + np.array(moment, float)

    def wing(self, point, force):
        """A force on one half wing goes into the body through two bolts at the root and two struts."""
        s = 1 if point[1] > 0 else -1
        side = lambda p: np.array([p[0], s * p[1], p[2]]) / 1000
        xf, xr = FRONT_LUG[0] / 1000, REAR_LUG[0] / 1000
        share = (xr - point[0]) / (xr - xf)
        y = abs(point[1]) - FRONT_LUG[1] / 1000
        for part, lug, top, sign in ((share, FRONT_LUG, STRUT_TOP["front"], 1), (1 - share, REAR_LUG, STRUT_TOP["rear"], -1)):
            root, foot, end = side(lug), side(STRUT_FOOT), side(top)
            u = (end - foot) / np.linalg.norm(end - foot)
            up = force[2] * part
            pull = up * y / ((abs(end[1]) - abs(root[1])) * u[2] - (end[2] - root[2]) * abs(u[1]))
            couple = sign * s * y * force[0] / (xr - xf)                       # the wing pulled back or forward
            f = np.array([force[0] / 2, force[1] / 2 + couple, up]) - pull * u
            name = "front" if sign > 0 else "rear"
            self.at(lug if s > 0 else left(lug), root, f, "wing root " + name)
            self.at(STRUT_FOOT if s > 0 else left(STRUT_FOOT), foot, pull * u, "strut " + name)

    def leg(self, s, up, aft=0.0, out=0.0, at_axle=False, rise=0.0):
        """Ground force on one wheel. The arm turns freely about its hinge, so the damper and the two lugs follow from balance alone."""
        side = lambda p: np.array([p[0], s * p[1], p[2]]) / 1000
        hub, eye = leg_points(rise)
        wheel = side(hub)
        if not at_axle:
            wheel[2] -= t.ARM_HUB[1]
        w = np.array([aft, s * out, up])
        top, low = side(DAMPER_TOP), side(eye)
        u = (top - low) / np.linalg.norm(top - low)
        inner, outer = side(HINGE[0]), side(HINGE[1])
        mid = (inner + outer) / 2
        m = np.cross(wheel - mid, w)
        push = m[1] / np.cross(low - mid, u)[1]                                # damper force on the body, along the damper
        rest = w - push * u
        m = m - push * np.cross(low - mid, u)
        dy = inner[1] - outer[1]                                               # moments about x and z go into the two lugs as pairs
        fz, fx = m[0] / dy, -m[2] / dy
        self.at(DAMPER_TOP if s > 0 else left(DAMPER_TOP), top, push * u, "damper")
        for lug, sign in ((HINGE[0], 1), (HINGE[1], -1)):
            f = np.array([rest[0] / 2 + sign * fx, rest[1] / 2, rest[2] / 2 + sign * fz])
            self.at(lug if s > 0 else left(lug), side(lug), f, "arm lug in" if sign > 0 else "arm lug out")
        return push


def weights(model, sizes, floats=False, people=True):
    """List of (kg, centre, function that puts a force there)."""
    out = []
    both = lambda js: [q for j in js for q in ((j, left(j)) if j[1] else (j,))]
    for name, kg, c, js in WEIGHTS:
        if name == "bags" and not people:
            continue
        out.append((kg, c, lambda L, f, c=c, js=both(js), name=name: L.shared(js, c, f, what=name)))
    if people:
        for name, kg, c, s in PEOPLE:
            out.append((kg, c, lambda L, f, c=c, s=s: L.shared([(x, s * y, z) for x, y, z in SEAT], c, f, what="seat")))
    for s in (1, -1):
        for share, y in WING_POINTS:
            c = (2.36, s * y, 2.22)
            out.append((WING_KG / 2 * share, c, lambda L, f, c=c: L.wing(c, f)))
        c = (2.33, s * 1.35, 2.20)
        out.append((FUEL_KG / 2, c, lambda L, f, c=c: L.wing(c, f)))
        if not floats:
            c = (1.70, s * 0.85, 0.45)
            out.append((LEGS / 2, c, lambda L, f, c=c, s=s: L.shared([p if s > 0 else left(p) for p in (on("L", 1118), on("L", 1450), on("C", 1450))], c, f)))
    own = np.zeros(model.n)
    for (g, a, b, _), l in zip(model.members, model.length):
        own[a] += section(*sizes[g])["a"] * l * RHO * MADE / 2
        own[b] += section(*sizes[g])["a"] * l * RHO * MADE / 2
    own_c = (own[:, None] * model.p).sum(0) / own.sum()
    def self_weight(L, f):
        pass
    out.append((own.sum(), tuple(own_c), None))
    people_kg = sum(p[1] for p in PEOPLE) + 40.0 if people else 0.0
    total = M - (0 if people else sum(p[1] for p in PEOPLE) + 40.0) - (107.0 if floats else 0.0)
    rest = total - sum(w[0] for w in out)
    c = (2.75, 0, 1.30)
    out.append((rest, c, lambda L, f, c=c, js=both(PANELS): L.shared(js, c, f)))
    return out, own


def balance(model, L, sizes, floats=False, people=True):
    """Adds the push-back of all masses, so that forces and moments are zero."""
    ws, own = weights(model, sizes, floats, people)
    kg = np.array([w[0] for w in ws])
    c = np.array([w[1] for w in ws])
    m = kg.sum()
    cg = (kg[:, None] * c).sum(0) / m
    inertia = np.diag([25.0, 120.0, 120.0])                                    # small turning inertia of the big single items
    for k, p in zip(kg, c):
        r = p - cg
        inertia += k * (np.dot(r, r) * np.eye(3) - np.outer(r, r))
    a = L.sum / m
    spin = np.linalg.solve(inertia, L.turn - np.cross(cg, L.sum))
    for (k, p, put) in ws:
        p = np.array(p)
        if put:
            put(L, -k * (a + np.cross(spin, p - cg)))
    for i, k in enumerate(own):                                                # the frame itself, joint by joint
        f = -k * (a + np.cross(spin, model.p[i] - cg))
        L.f[6 * i:6 * i + 3] += f
        L.sum += f
        L.turn += np.cross(model.p[i], f)
    left_over = L.turn.copy()
    js = [on("L", 1935), left(on("L", 1935)), on("L", 3100), left(on("L", 3100)), on("U", 1935), left(on("U", 1935)), on("U", 3100), left(on("U", 3100))]
    L.shared(js, (0, 0, 0), -L.sum, -left_over)
    return a / G, m, cg, spin


# ---------------------------------------------------------------- load cases. All values are the hardest load expected in use; FACTOR comes on top
Q_A = t.LIMIT_G * M * G / (1.5 * b2.S)       # air pressure at the highest speed for full control use, Pa
LEG = M * G / 2                              # parked load of one main wheel, N


@lru_cache(None)
def leg_peak(sink=t.HARD_SINK) -> float:
    return t.drop(sink, M, **t.GEAR_NEW)["peak"]


@lru_cache(None)
def _floats() -> dict:
    return b3s.frame()["cases"]


CHUTE = 41.0e3            # N, highest pull while the parachute opens: the maker's curve for 990 kg at 270 km/h (146 kt), Galaxy GRS 6 800-990 SDS. Our red line is 130 kt


@lru_cache(None)
def cases() -> dict:
    """name -> (function that puts the outer forces on, options)."""
    out = {}
    lift = lambda L, share=0.6: [L.wing((FRONT_LUG[0] / 1000 * share + REAR_LUG[0] / 1000 * (1 - share), s * LIFT_Y, 2.25), (0, 0, M * G / 3)) for s in (1, -1)]
    p = leg_peak(t.SINK)                                                       # breaking load: 1.5 times a landing at this speed. The old US rule asks for 3.05 m/s
    hard = dict(first=leg_peak() / p)                                          # and no lasting bend at HARD_SINK
    def landing(name, legs, tilt=0.0, rise=0.0, **k):
        def put(L):
            lift(L)
            for s, up, aft, side, axle in legs:
                c, q = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
                up, aft, side = up * LEG, aft * LEG, side * LEG
                L.leg(s, up * c + aft * q, aft * c - up * q, side, axle, rise)
        out[name] = (put, k)
    landing("hard landing, both wheels", [(s, p, 0, 0, False) for s in (1, -1)], rise=PRESSED, **hard)
    landing("hard landing, wheels spin up", [(s, p, 0.25 * p, 0, False) for s in (1, -1)], rise=PRESSED, **hard)
    landing("hard landing, tail low", [(s, p, 0, 0, False) for s in (1, -1)], tilt=12, rise=PRESSED, **hard)
    landing("hard landing, tail low, spin up", [(s, p, 0.25 * p, 0, False) for s in (1, -1)], tilt=12, rise=PRESSED, **hard)
    # the damper pushes nearly as hard at once, with the wheel still at its parked place
    landing("hard landing, first push", [(s, EARLY * p, 0, 0, False) for s in (1, -1)], rise=0.0, **hard)
    landing("hard landing, first push, wheels spin up", [(s, EARLY * p, 0.25 * EARLY * p, 0, False) for s in (1, -1)], rise=0.0, **hard)
    landing("hard landing, first push, tail low", [(s, EARLY * p, 0, 0, False) for s in (1, -1)], tilt=12, rise=0.0, **hard)
    for s, n in ((1, "right"), (-1, "left")):
        landing(f"hard landing on the {n} wheel", [(s, p, 0.25 * p, 0, False)], rise=PRESSED)
        landing(f"hard landing on the {n} wheel, first push", [(s, EARLY * p, 0.25 * EARLY * p, 0, False)], rise=0.0)
        landing(f"drifting, {n} wheel first, pushed in", [(s, 0.65 * p, 0, -1.0, False)], rise=PRESSED / 2)
        landing(f"drifting, {n} wheel first, pushed out", [(s, 0.65 * p, 0, 1.0, False)], rise=PRESSED / 2)
        landing(f"{n} wheel hits a rock", [(s, 3.0, 1.5, 0, True), (-s, 1.0, 0, 0, False)])
    landing("sideways slide", [(1, 1.33, 0, 0.5 * 2, False), (-1, 1.33, 0, -0.33 * 2, False)], rise=PRESSED / 2)
    landing("sideways slide, other way", [(-1, 1.33, 0, 0.5 * 2, False), (1, 1.33, 0, -0.33 * 2, False)], rise=PRESSED / 2)
    landing("full brakes", [(s, 1.33, 0.8 * 1.33, 0, False) for s in (1, -1)], rise=PRESSED / 2)
    landing("one brake", [(1, 1.33, 0.8 * 1.33, 0, False), (-1, 1.33, 0, 0, False)], rise=PRESSED / 2)

    def flight(name, n, share, other=1.0, forward=0.0, torque=0.0, side=0.0):
        """n: G; share: part of the lift on the front spar; other: lift of the left wing against the right one; forward: pull along the chord, part of the lift."""
        def put(L):
            x = FRONT_LUG[0] / 1000 * share + REAR_LUG[0] / 1000 * (1 - share)
            x_cg, x_t = 2.24, 6.75
            total = n * M * G
            tail = total * (x_cg - x) / (x_t - x)
            wing = total - tail
            for s, part in ((1, 2 / (1 + other) / 2), (-1, 2 * other / (1 + other) / 2)):
                L.wing((x, s * LIFT_Y, 2.25), (-forward * wing * part, 0, wing * part))
            tail_up(L, tail)
            if torque or side:
                L.shared([on("L", 1118), left(on("L", 1118)), on("U", 1118), left(on("U", 1118))], (0.62, 0, 1.32), (-2800.0, side * 180 * G, 0), (torque, 0, 0), "engine and propeller")
        out[name] = (put, {})
    def tail_up(L, f, twist=0.0):
        L.shared([(6845.8, 0, 1702), on("U", 6490), left(on("U", 6490))], (6.70, 0, 1.70), (0, 0, f), (twist, 0, 0), "tailplane")
    g = t.LIMIT_G
    flight("pull-up, slow", g, 0.90, forward=0.20, torque=2 * 422)
    flight("pull-up, fast", g, 0.65)
    flight("pull-up while rolling", 0.75 * g, 0.75, other=0.6)
    flight("rough air downward", -0.4 * g, 0.90)
    flight("rough air downward, fast", -0.4 * g, 0.65)
    flight("engine at full power, side gust", 1.0, 0.7, torque=2 * 422, side=1.5)
    def tail(name, f, twist=0.0, fin=0.0):
        def put(L):
            for s in (1, -1):
                L.wing((2.30, s * LIFT_Y, 2.25), (0, 0, M * G / 2))
            tail_up(L, f, twist)
            if fin:
                L.shared([(6845.8, 0, 1702)] + [q for p in (on("U", 5780), on("U", 6490), on("L", 6490)) for q in (p, left(p))], (6.65, 0, 2.45), (0, fin, 0), what="fin and rudder")
        out[name] = (put, {})
    h, v = 0.8 * Q_A * b2.S_H, 0.6 * Q_A * 2.4                                 # a short fin and 28 degrees of rudder reach about 0.6
    tail("elevator full up", -h); tail("elevator full down", h); tail("uneven load on the tail", -h * 0.825, twist=0.35 * h / 2 * 1.0)
    tail("full rudder", 0, fin=v); tail("full rudder and elevator", -0.75 * h, fin=0.75 * v)
    def on_tail(name, angle, force, where, first):
        def put(L):
            q = tw.on_frame(angle, force, where)
            for s in (1, -1):
                L.at(TAIL_HINGE if s > 0 else left(TAIL_HINGE), (TAIL_HINGE[0] / 1000, s * tw.HINGE_Y / 1000, TAIL_HINGE[2] / 1000), q["ends"][s], "tail wheel hinge")
                L.wing((2.30, s * LIFT_Y, 2.25), (0, 0, M * G / 3))
            L.at(TAIL_BAR, (tw.TOP[0] / 1000, 0, tw.TOP[1] / 1000), q["top"], "tail wheel damper")
        out["tail wheel: " + name] = (put, dict(first=first))
    for name, c in tw.cases().items():
        on_tail(name, *c)
    # rules that already give the breaking load: divided by FACTOR here
    def crash(L):
        for name, kg, c, s in PEOPLE:
            f = 9 * G * kg / FACTOR
            L.shared([(x, s * y, z) for x, y, z in SEAT], (2.30, s * 0.27, 0.90), (-0.6 * f, 0, 0), what="seat")
            L.at((2770, s * 260, 1586.1), (2.77, s * 0.26, 1.586), (-0.4 * f, 0, 0))
        f = 9 * G * 40 / FACTOR
        L.shared([q for x in (3100, 3600) for q in (on("L", x), left(on("L", x)))], (3.2, 0, 0.90), (-f, 0, 0))
    out["sudden stop, 9 G in the belts"] = (crash, dict(people=False))
    def over(L):
        for s in (1, -1):
            L.at((2101, s * 470, 2250), (2.101, s * 0.47, 2.27), (0.5 * M * G, 0, -1.0 * M * G))
    out["upside down on the wing, 3 G"] = (over, {})
    def chute(L):
        for s in (1, -1):
            for x in (1980, 3100):
                L.at((x, s * 445.2, 2076), (x / 1000, s * 0.43, 2.058), (0.35 * CHUTE / 4, 0, CHUTE / 4), f"parachute strap {x}")
    out["parachute opens at 145 kt"] = (chute, {})
    for name, c in _floats().items():
        def put(L, c=c):
            lift(L)
            for key, f in c["push_kn"].items():
                s = 1 if key[1] == "r" else -1
                f = np.array(f) * 1000
                if key[0] == "F":
                    for lug in HINGE:
                        L.at(lug if s > 0 else left(lug), (1.150, s * lug[1] / 1000, 0.720), f / 2, "arm lug in" if lug == HINGE[0] else "arm lug out")
                else:
                    L.at((3150, s * 330, FLOOR), (3.150, s * 0.330, 0.720), f, "rear float point")
        out["floats: " + name] = (put, dict(floats=True))
    return out


# ---------------------------------------------------------------- solve and size
def forces(model, sizes):
    """Outer forces with the push-back of the masses, one column for each case."""
    fs, info = [], {}
    for name, (put, opt) in cases().items():
        L = Loads(model)
        put(L)
        more = {k: v for k, v in opt.items() if k != "first"}
        a, m, cg, spin = balance(model, L, sizes, **more)
        info[name] = dict(g=a.tolist(), kg=float(m), cg=cg.tolist(), first=opt.get("first", 1.0), bolts=L.log)
        fs.append(L.f)
    return list(info), np.array(fs).T, info


def solve(model, sizes, f, soft=None, ends=False):
    """Forces in every tube: axial (pull positive) and the larger bending of its two ends, for each case. Also the movements of the joints."""
    k, parts = model.stiffness(sizes, soft)
    hold = [model.near(q) for q in (on("L", 1935), left(on("L", 1935)), on("U", 3100))]
    fixed = [6 * hold[0], 6 * hold[0] + 1, 6 * hold[0] + 2, 6 * hold[1], 6 * hold[1] + 2, 6 * hold[2] + 2]
    free = np.setdiff1d(np.arange(6 * model.n), fixed)
    u = np.zeros_like(f)
    u[free] = np.linalg.solve(k[np.ix_(free, free)], f[free])
    left_over = np.abs(k[fixed] @ u - f[fixed]).max()
    if left_over > 2.0:
        raise RuntimeError(f"not in balance: {left_over:.1f} N")
    e = np.einsum("mij,mjc->mic", parts, u[model.dofs])                         # member, 12 end forces, case
    out = e[:, 6], np.maximum(np.hypot(e[:, 4], e[:, 5]), np.hypot(e[:, 10], e[:, 11])), u
    return (*out, e) if ends else out                                          # e: x along the tube, first end then second


def table(model, sizes):
    """Section values of all members as arrays."""
    ss = [section(*sizes[g]) for g in model.groups]
    v = {k: np.array([s[k] for s in ss])[:, None] for k in ("a", "z", "i")}
    v["fold"] = np.array([min(STRONG, push_limit(s, l)) for s, l in zip(ss, model.length)])[:, None]
    return v


def use(v, axial, bend):
    """Part used at the breaking load, as in used(), for all members and cases."""
    return FACTOR * (np.where(axial >= 0, axial / STRONG, -axial / v["fold"]) / v["a"] + bend / v["z"] / PLASTIC / STRONG)


SOFTEST = 0.05


def settle(model, sizes, f, rounds=10, ends=False):
    """Steel bends before it breaks: joints that reach their limit pass bending on to their neighbours. Any spread of forces that is in
    balance and stays below the strength everywhere is a cautious estimate (lower bound theorem). Returns the best one found."""
    v = table(model, sizes)
    soft = np.ones(len(model.members))
    best = None
    for _ in range(rounds):
        axial, bend, u, e = solve(model, sizes, f, soft, True)
        q = use(v, axial, bend)
        if best is None or q.max() < best[0].max():
            best = (q, axial, bend, e) if ends else (q, axial, bend)
        room = np.maximum(0.08, 1 - FACTOR * np.where(axial >= 0, axial / STRONG, -axial / v["fold"]) / v["a"])
        need = (FACTOR * bend / v["z"] / PLASTIC / STRONG / room).max(1)
        if q.max() <= 0.97:
            break
        soft = np.clip(soft * np.clip(0.9 / np.maximum(need, 1e-9), 0.4, 1.5), SOFTEST, 1.0)
    return best


def check(model, sizes, loads=None) -> dict:
    """group -> the harder of the two checks: no lasting bend in use, no break at FACTOR times that."""
    names, f, info = loads or forces(model, sizes)
    v = table(model, sizes)
    axial, bend, _ = solve(model, sizes, f)
    first = np.abs(axial) / v["a"] / YIELD + bend / v["z"] / FULL_HINGE / YIELD
    first = first * np.array([info[n]["first"] for n in names])
    q2, axial2, bend2 = settle(model, sizes, f)
    worst = {}
    for q, ax, be, kind in ((first, axial, bend, "bends"), (q2, axial2, bend2, "breaks")):
        for m, g in enumerate(model.groups):
            c = int(q[m].argmax())
            if q[m, c] > worst.get(g, dict(used=0))["used"]:
                worst[g] = dict(used=float(q[m, c]), kind=kind, first=info[names[c]]["first"], case=names[c], axial=float(ax[m, c]), bend=float(be[m, c]), length=float(model.length[m]))
    return worst


def first_sizes(tube_list, wall=None) -> dict:
    guess = {0.5: .035, 0.625: .035, 0.75: .035, 0.875: .035, 1.0: .035, 1.125: .049, 1.25: .049, 1.5: .049}
    return {g: (d, wall or guess[d]) for g, _, d, _ in tube_list}


def menu(tube_list) -> dict:
    """Tubes that may be used for each group, lightest first."""
    out = {}
    for g, _, d, _ in tube_list:
        out[g] = sorted(((o, w) for o in STOCK for w in STOCK[o] if d - 0.126 < o <= ROOM.get(g, d + 0.5)), key=lambda q: section(*q)["a"])
    return out


def size(tube_list, aim=1.0, rounds=40, start=None):
    """Starts with thin tubes and makes the overloaded ones one step heavier, again and again. Thin first: a stiff tube draws bending to itself."""
    model = Model(tube_list)
    choice = menu(tube_list)
    sizes = dict(start or {g: choice[g][0] for g in choice})
    for r in range(rounds):
        if r % 5 == 0:
            loads = forces(model, sizes)                                       # only the weight of the frame itself changes, so not every round
        w = check(model, sizes, loads)
        moved = False
        for g, q in w.items():
            if q["used"] <= aim:
                continue
            s0, a0 = section(*sizes[g]), section(*sizes[g])["a"]
            strong = lambda s: 1 / (max(1e-9, abs(q["axial"]) / s["a"] / (STRONG if q["axial"] >= 0 else min(STRONG, push_limit(s, q["length"]))) + q["bend"] / s["z"] / STRONG))
            goal = strong(s0) * min(1.35, max(1.03, q["used"] / aim))
            for s in choice[g]:                                                # the lightest that is enough for these forces, at most about a third stronger per round
                if section(*s)["a"] > a0 * 0.999 and s != sizes[g] and strong(section(*s)) >= goal:
                    sizes[g], moved = s, True
                    break
            else:
                if choice[g][-1] != sizes[g]:
                    sizes[g], moved = choice[g][-1], True
        if not moved:
            break
    return model, sizes, check(model, sizes)


def trim(tube_list, sizes, seconds=60.0, seed=0):
    """Tries small changes by chance: a few tubes lighter, now and then one heavier. Keeps each change that makes the frame lighter and still passes."""
    import random
    import time
    dice, end = random.Random(seed), time.time() + seconds
    model, choice = Model(tube_list), menu(tube_list)
    long = {g: sum(l for q, l in zip(model.groups, model.length) if q == g) for g in choice}
    now, loads = dict(sizes), forces(model, sizes)
    state, kg = check(model, now, loads), model.weight(now)
    while time.time() < end:
        new = dict(now)
        for g in set(dice.choices(list(new), [long[g] * section(*now[g])["a"] * max(0.02, 1.1 - state[g]["used"]) for g in new], k=dice.choice((1, 1, 2, 3)))):
            new[g] = choice[g][max(0, choice[g].index(new[g]) - dice.choice((1, 1, 2)))]
        if dice.random() < 0.45:
            g = max(dice.sample(list(new), 12), key=lambda g: state[g]["used"])
            new[g] = choice[g][min(len(choice[g]) - 1, choice[g].index(now[g]) + 1)]
        if model.weight(new) >= kg - 1e-6:
            continue
        q = check(model, new, loads)
        if max(v["used"] for v in q.values()) <= 0.999:
            now, state, kg = new, q, model.weight(new)
    return now


# found with size() and then trim(): many small random changes, a change stays when the frame gets lighter and still passes every case. Written down
# here so that the drawing, the weights and the tests use the same numbers: outer diameter and wall, inches
SIZES = {
    "low front": (0.875, .049), "low screen": (0.875, .049), "low cabin": (1.25, .058), "low bags": (1.125, .035), "low tail": (1, .028),
    "top front": (0.875, .049), "top screen": (1, .058), "screen post in": (1, .058), "screen rung": (1, .058), "corner brace": (0.625, .028),
    "corner foot": (0.75, .035), "top cabin": (1, .035), "top bags": (0.875, .035), "top tail": (1, .028), "tail end": (0.875, .049),
    "tail tip": (0.875, .049), "sill front": (0.875, .058), "sill cabin": (1.5, .058), "sill bags": (1, .028), "belt front": (1.125, .095),
    "belt back": (1, .035), "upright low 1118": (1.25, .12), "upright 1118": (1, .049), "upright top 1118": (1.125, .035),
    "upright low 1450": (1.25, .083), "upright 1450": (0.625, .035), "upright top 1450": (1.125, .065), "upright low 1935": (1.25, .083),
    "upright 1935": (1.125, .058), "upright top 1935": (1, .058), "upright low 2770": (1.125, .035), "upright 2770": (0.625, .028),
    "upright top 2770": (1, .028), "upright low 3100": (1.25, .049), "upright 3100": (1, .049), "upright top 3100": (1, .035),
    "upright low 3600": (1.25, .058), "upright 3600": (0.625, .028), "upright top 3600": (0.625, .028), "side brace 1": (0.875, .065),
    "side brace 2": (1.125, .049), "door brace": (0.75, .049), "side brace 3": (0.75, .028), "side brace 4": (0.625, .028), "sill brace 1": (1, .058),
    "sill brace 2": (0.875, .049), "tail side brace 1": (0.75, .028), "tail side brace 2": (0.625, .028), "tail side brace 3": (0.625, .028),
    "tail side brace 4": (0.875, .035), "tail upright": (0.625, .028), "tail brace": (0.75, .028), "hinge brace": (0.625, .035),
    "wing post": (1.125, .058), "wing brace": (1, .058), "wing cross front": (1.25, .095), "wing cross rear": (1.125, .035), "arm tube": (1.25, .095),
    "arm tube in": (1.25, .083), "arm tie in": (0.875, .049), "arm tie out": (1, .049), "arm post": (1.125, .049), "firewall post": (1, .035),
    "damper strut up": (1, .058), "damper strut low": (1, .058), "damper post": (0.875, .095), "damper strut fore": (0.75, .028),
    "strut foot": (0.75, .028), "strut tie": (0.75, .058), "firewall brace": (0.875, .035), "cross mid 1450": (1.125, .049),
    "roof brace back": (0.625, .028), "cross low 1118": (1.25, .095), "cross low 1450": (0.625, .028), "cross low 1935": (0.75, .028),
    "cross low 2770": (0.75, .028), "cross low 3100": (0.875, .065), "cross low 3600": (0.75, .028), "cross top 1118": (0.875, .049),
    "cross top 1450": (1.25, .083), "cross top 1935": (0.875, .095), "cross top 2770": (0.625, .028), "cross top 3100": (0.625, .028),
    "cross top 3600": (0.625, .028), "tail cross": (1, .035), "tail wheel bar": (1.5, .083), "cross firewall": (0.75, .028),
    "floor brace": (0.875, .049), "floor brace back": (0.875, .083), "tail cross brace": (0.75, .028), "roof brace": (0.875, .049), "tail post": (1.25, .058), "fin post": (0.875, .035),
    "tail foot": (0.625, .028), "seat bar": (1.125, .035), "chute bar": (0.625, .035), "belt bar": (1.125, .049), "strong point tie": (0.625, .028),
    "rear point tie": (1.125, .065),
}


def shake(model, sizes, f) -> np.ndarray:
    """For each case: how many times the load in use the whole frame carries before it folds as a whole. Must stay above FACTOR."""
    k, parts = model.stiffness(sizes)
    axial, _, _ = solve(model, sizes, f)
    hold = [model.near(q) for q in (on("L", 1935), left(on("L", 1935)), on("U", 3100))]
    free = np.setdiff1d(np.arange(6 * model.n), [6 * hold[0], 6 * hold[0] + 1, 6 * hold[0] + 2, 6 * hold[1], 6 * hold[1] + 2, 6 * hold[2] + 2])
    low = np.linalg.inv(np.linalg.cholesky(k[np.ix_(free, free)]))
    one = []                                                                   # extra stiffness from a pull of 1 N in each tube
    for (_, a, b, _), l in zip(model.members, model.length):
        _, r, _ = b3s.beam_matrix(model.p[a], model.p[b], E, SHEAR, 1.0, 1.0, 2.0)
        g = np.zeros((12, 12))
        for (v1, r1, v2, r2), q in (((1, 5, 7, 11), 1), ((2, 4, 8, 10), -1)):
            m = np.array([[36, 3 * l * q, -36, 3 * l * q], [3 * l * q, 4 * l * l, -3 * l * q, -l * l], [-36, -3 * l * q, 36, -3 * l * q], [3 * l * q, -l * l, -3 * l * q, 4 * l * l]]) / (30 * l)
            g[np.ix_((v1, r1, v2, r2), (v1, r1, v2, r2))] += m
        one.append(r.T @ g @ r)
    out = []
    for c in range(f.shape[1]):
        kg = np.bincount(model.where, (np.array(one) * axial[:, c][:, None, None]).ravel(), 36 * model.n**2).reshape(6 * model.n, -1)[np.ix_(free, free)]
        worst = np.linalg.eigvalsh(low @ kg @ low.T)[0]
        out.append(np.inf if worst >= 0 else -1 / worst)
    return np.array(out)


def result() -> dict:
    model = Model(tubes())
    w = check(model, SIZES)
    return dict(tubes=model.weight(SIZES), welded=model.weight(SIZES) * MADE, worst=max(q["used"] for q in w.values()), groups=w)


if __name__ == "__main__":
    r = result()
    print(f"tubes {r['tubes']:.1f} kg, welded {r['welded']:.1f} kg, hardest worked tube {100 * r['worst']:.0f} %")
    for g, q in sorted(r["groups"].items(), key=lambda q: -q[1]["used"]):
        print(f"{g:20s} {SIZES[g][0]:6.3f} x {SIZES[g][1]:.3f} in  {100 * q['used']:4.0f} %  {q['kind']:6s} {q['case']}")
