"""Flutter: from which speed on can the wing or the tail start to shake itself apart? A first estimate, to be redone and tested by an engineer.

Method: the few lowest bending and twisting shapes of the wing, the tailplane and the rear body from their own stiffness, the aileron, elevator or rudder
turning on its hinge, and the air forces on a wing section that moves and has a flap (Theodorsen, NACA report 496), strip by strip. The delay of the air is
R. T. Jones's approximation. The speed is raised until one movement grows by itself. The cables of the controls stretch, so every cable stiffness from none
to stiff is tried and the worst one counts.

Axes as in land.py: x aft, y right, z up, metres. Displacement is positive down, nose up and trailing edge down are positive turns.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from . import b3, b3s, frame, land as b2, light, tough as t
from .core import KT, RHO0

DAMPING = 0.01                    # part of critical damping that wood, fabric, joints and cables bring: careful value


# ---------------------------------------------------------------- air forces on a section with a flap
def theodorsen_t(c: float, a: float) -> dict:
    """The constants of NACA report 496 for a hinge at c and a turning axis at a, both in half chords behind the middle."""
    r, u = math.sqrt(1 - c * c), math.acos(c)
    T = {1: -r * (2 + c * c) / 3 + c * u, 3: -(1 / 8 + c * c) * u * u + c * r * u * (7 + 2 * c * c) / 4 - (1 - c * c) * (5 * c * c + 4) / 8, 4: -u + c * r, 5: -(1 - c * c) - u * u + 2 * c * r * u,
         7: -(1 / 8 + c * c) * u + c * r * (7 + 2 * c * c) / 8, 8: -r * (2 * c * c + 1) / 3 + c * u, 10: r + u, 11: u * (1 - 2 * c) + r * (2 - c), 12: r * (2 + c) - u * (2 * c + 1)}
    T[9] = 0.5 * (r**3 / 3 + a * T[4])
    T[13] = 0.5 * (-T[7] - (c - a) * T[1])
    return T


def section(b: float, a: float, c: float):
    """Air force = accel * second derivative + v * rate * first derivative + v2 * place * position, plus C(k) * v * down x (v * p0 + p1). Per metre of span, density 1."""
    T, pi = theodorsen_t(c, a), math.pi
    accel = -b * b * np.array([[pi, -pi * b * a, -T[1] * b], [-pi * a * b, pi * b * b * (1 / 8 + a * a), -(T[7] + (c - a) * T[1]) * b * b], [-T[1] * b, 2 * T[13] * b * b, -T[3] * b * b / pi]])
    rate = -b * b * np.array([[0, pi, -T[4]], [0, pi * (0.5 - a) * b, (T[1] - T[8] - (c - a) * T[4] + 0.5 * T[11]) * b], [0, (-2 * T[9] - T[1] + T[4] * (a - 0.5)) * b, -b * T[4] * T[11] / (2 * pi)]])
    place = -b * b * np.array([[0, 0, 0], [0, 0, T[4] + T[10]], [0, 0, (T[5] - T[4] * T[10]) / pi]])
    down = np.array([-2 * pi * b, 2 * pi * b * b * (a + 0.5), -b * b * T[12]])
    return accel, rate, place, down, np.array([0, 1, T[10] / pi]), np.array([1, b * (0.5 - a), b * T[11] / (2 * pi)])


LAG = ((0.165, 0.0455), (0.335, 0.3))           # part of the lift that comes late, and how fast it comes


def lag(k: float) -> complex:
    """How much of the steady lift is there when the section swings: 1 when slow, 0.5 when fast."""
    k = max(k, 1e-4)
    return 1 - sum(p / (1 - 1j * q / k) for p, q in LAG)


class Shake:
    """strips: (width, half chord, a, c, 3 x n matrix that gives sinking, twist and flap angle of the strip from the n movements, lift of the real surface with its ends as part of an endless one)."""

    def __init__(self, m, k, strips):
        self.m, self.k, self.n, self.rho = m, k, len(m), RHO0
        self.a, self.r, self.p = (np.zeros((self.n, self.n)) for _ in range(3))
        self.c0, self.c1 = np.zeros_like(self.a), np.zeros_like(self.a)
        self.b = max(s[1] for s in strips)
        for dy, b, a, c, phi, span in strips:
            accel, rate, place, down, p0, p1 = section(b, a, c)
            for name, q in (("a", accel), ("r", rate), ("p", place), ("c0", span * np.outer(down, p0)), ("c1", span * np.outer(down, p1))):
                setattr(self, name, getattr(self, name) + dy * phi.T @ q @ phi)
        w2, v = np.linalg.eig(np.linalg.solve(m, k))
        o = np.argsort(w2.real)
        self.still, v = np.sqrt(np.maximum(w2.real[o], 0)), v.real[:, o]
        self.d = m @ v @ np.diag(2 * DAMPING * self.still / np.einsum("in,ij,jn->n", v, m, v)) @ v.T @ m

    def roots(self, v: float) -> np.ndarray:
        """All movements at true air speed v at once. The lag of the lift is 1 - part * s / (s + b * v / chord) for each of two parts, which needs two more unknowns per movement."""
        rho, n = self.rho, self.n
        one, no = np.eye(n), np.zeros((n, n))
        place, rate = rho * v * v * self.c0, rho * v * self.c1                 # the part of the lift that lags
        slow = [q * v / self.b for _, q in LAG]
        left = 1 - sum(p for p, _ in LAG)
        m = np.linalg.inv(self.m - rho * self.a)
        rows = [np.hstack([no, one, no, no]),
                m @ np.hstack([rho * v * v * self.p - self.k + left * place, rho * v * self.r - self.d + left * rate, *(p * q * one for (p, _), q in zip(LAG, slow))])]
        rows += [np.hstack([place, rate, -slow[0] * one, no]), np.hstack([place, rate, no, -slow[1] * one])]
        return np.linalg.eigvals(np.vstack(rows))

    def growth(self, v: float) -> tuple:
        """The movement that fades slowest, or grows fastest: growth as part of critical, and its frequency in Hz. 1 means it is pushed away without shaking."""
        s = self.roots(v * math.sqrt(RHO0 / self.rho))                          # v is equivalent air speed; the air itself moves faster in thin air
        if (s[abs(s.imag) < 1e-6].real > 1e-6).any():
            return 1.0, 0.0
        s = s[s.imag > 1e-6]
        g = s.real / abs(s)
        return float(g.max()), float(s[g.argmax()].imag / 2 / math.pi)

    def speed(self, top=160.0, step=4.0) -> tuple:
        """Lowest speed in m/s, equivalent air speed, at which a movement no longer fades. top if there is none below."""
        last = step
        for v in np.arange(2 * step, top + step, step):
            if self.growth(v)[0] > 0:
                lo, hi = last, v
                for _ in range(8):
                    mid = (lo + hi) / 2
                    lo, hi = (lo, mid) if self.growth(mid)[0] > 0 else (mid, hi)
                return hi, self.growth(hi)[1]
            last = v
        return top, 0.0


# ---------------------------------------------------------------- beams side by side, joined by ribs
def beams(y, stiff, xs, pins, springs, n_modes, weights, twist=None):
    """Shapes of a surface with two spars. y: joints; stiff: bending stiffness of each spar as function of y; xs: their x; pins: (spar, joint number) held;
    springs: (spar, joint, N/m); twist: stiffness against twisting besides the bending of the spars, N m2 as function of y; weights: (kg, x, y) of everything that does not turn on the hinge. Returns frequencies and a function (x, y) -> sinking of each shape, and twist."""
    n = len(y)
    k = np.zeros((4 * n, 4 * n))
    at = lambda s, i: 2 * (s * n + i)
    for s in (0, 1):
        for i in range(n - 1):
            l = y[i + 1] - y[i]
            ei = stiff[s](0.5 * (y[i] + y[i + 1]))
            d = [at(s, i), at(s, i) + 1, at(s, i + 1), at(s, i + 1) + 1]
            k[np.ix_(d, d)] += ei / l**3 * np.array([[12, 6 * l, -12, 6 * l], [6 * l, 4 * l * l, -6 * l, 2 * l * l], [-12, -6 * l, 12, -6 * l], [6 * l, 2 * l * l, -6 * l, 4 * l * l]])
    for s, i, q in springs:
        k[at(s, i), at(s, i)] += q
    for i in range(n - 1 if twist else 0):
        turn = np.zeros(4 * n)
        turn[[at(1, i + 1), at(0, i), at(0, i + 1), at(1, i)]] = np.array([1, 1, -1, -1]) / (xs[1] - xs[0])
        k += twist(0.5 * (y[i] + y[i + 1])) / (y[i + 1] - y[i]) * np.outer(turn, turn)

    def row(x, yy):
        i = min(max(int(np.searchsorted(y, yy)) - 1, 0), n - 2)
        l = y[i + 1] - y[i]
        e = min(max((yy - y[i]) / l, 0), 1)
        h = (1 - 3 * e**2 + 2 * e**3, l * (e - 2 * e**2 + e**3), 3 * e**2 - 2 * e**3, l * (e**3 - e**2))
        r, f = np.zeros(4 * n), (x - xs[0]) / (xs[1] - xs[0])
        for s, part in ((0, 1 - f), (1, f)):
            r[[at(s, i), at(s, i) + 1, at(s, i + 1), at(s, i + 1) + 1]] += part * np.array(h)
        return r

    m = 1e-6 * np.eye(4 * n)
    for kg, x, yy in weights:
        r = row(x, yy)
        m += kg * np.outer(r, r)
    free = np.setdiff1d(np.arange(4 * n), [at(s, i) for s, i in pins])
    low = np.linalg.inv(np.linalg.cholesky(m[np.ix_(free, free)]))
    w2, v = np.linalg.eigh(low @ k[np.ix_(free, free)] @ low.T)
    shapes = np.zeros((4 * n, n_modes))
    shapes[free] = (low.T @ v)[:, :n_modes]
    return np.sqrt(w2[:n_modes]), lambda x, yy: row(x, yy) @ shapes, lambda yy: (row(xs[1], yy) - row(xs[0], yy)) @ shapes / (xs[1] - xs[0])


# ---------------------------------------------------------------- what the 3D model says about the moving surfaces
# kg, centre behind the hinge and moment of inertia about it, spread over the skin as drawn. One aileron, both elevators with tab, the rudder with its red cap and horn
AILERON = dict(kg=2.583, arm=0.136, inertia=0.0633, hinge=(2.883, 2.232), y=(3.44, 5.89))
ELEVATOR = dict(kg=3.80, arm=0.176, inertia=0.160, hinge=(6.900, 1.702), y=(0.062, 1.847))
RUDDER_OLD = dict(kg=5.35, arm=0.198, inertia=0.306)
RUDDER = dict(kg=3.10, arm=0.176, inertia=0.155)                               # panels as light for their size as the elevators
ROD = 14.6                                                                     # stiffness of carbon rod against spruce, 131 to 9 GPa
AILERON_FIRST = dict(AILERON, kg=2.40, arm=0.123, inertia=0.0465)      # the first drawing: no tab on the back edge
AILERON_LINE = np.linspace(AILERON["y"][0] + 0.05, AILERON["y"][1] - 0.05, 12)


def flap_points(f: dict) -> list:
    """(part of the weight, metres behind the hinge): two points with the weight, centre and inertia of the surface."""
    s = math.sqrt(max(f["inertia"] / f["kg"] - f["arm"] ** 2, 1e-9))
    return [(0.5, f["arm"] - s), (0.5, f["arm"] + s)]


@lru_cache(None)
def _wing_parts():
    y = np.linspace(t.ROOT_PIN, t.HALF, 23)
    y[np.argmin(abs(y - t.STRUT_Y))] = t.STRUT_Y
    ei = []
    for which in ("front", "rear"):
        b = light.BEAMS[which]
        inner, tip = light.beam(which, b["rods"], b["web"])["i"], light.beam(which, b["tip_rods"], b["web_out"])["i"]
        ei.append(lambda a, inner=inner, tip=tip: t.E_WOOD * (inner + (tip - inner) * max(0.0, (a - light.CHANGE_Y) / (t.HALF - light.CHANGE_Y))))
    length = math.hypot(b2.STRUT_DROP, t.STRUT_Y - 0.58)
    j = int(np.argmin(abs(y - t.STRUT_Y)))
    hold = []
    for s, (d, wall) in enumerate(light.STRUTS.values()):
        area = math.pi / 4 * (d**2 - (d - 2 * wall) ** 2)
        hold.append((s, j, 0.7 * light.ALU_E * area / length * (b2.STRUT_DROP / length) ** 2))          # 0.7: end fittings, frame
    return y, ei, hold


WING_X, WING_KG_HALF = 2.37, 46.0          # the half wing without strut and aileron, from the drawn parts: 115 kg for both sides with struts


# ---------------------------------------------------------------- closed nose: on the outer wing the hard nose runs back to the front spar, so nose skin, strips and spar web form a tube that resists twisting
CLOSED_FROM = 2.52                                                              # m, rib from which on the nose is closed. Further in, the V of the struts already stops the twist
NOSE = dict(area=0.0626, front=0.355, back=0.464, web=0.218, count=0.7)         # m2 inside, m around: nose skin, strips above and below, spar web, from the drawn rib; count: part that is left after joints and ripples
PLY_G = 2.4e9                                                                   # N/m2 in shear, birch plywood with its grain at 45 degrees. Careful value of my own, to be tested
CLOTH_G, CLOTH_FIBRE, FIBRE_RHO = 26e9, 0.5, 1800                               # carbon cloth laid at 45 degrees by hand
CLOTH = dict(nose=0.200, strip=2 * 0.093)                                       # kg/m2: one layer on 1.2 mm plywood; one thin layer on each side of 3 mm hard foam
NOSE_PLY = 1.2e-3


def cloth(kg_m2: float) -> float:
    """Shear stiffness of a sheet of this cloth, N/m."""
    return CLOTH_G * kg_m2 / FIBRE_RHO / CLOTH_FIBRE


def box(y: float) -> float:
    """Stiffness of the closed nose against twisting, N m2."""
    if y < CLOSED_FROM:
        return 0.0
    n = NOSE
    return n["count"] * 4 * n["area"] ** 2 / (n["front"] / (PLY_G * NOSE_PLY + cloth(CLOTH["nose"])) + n["back"] / cloth(CLOTH["strip"]) + n["web"] / PLY_G / light.BEAMS["front"]["web_out"])


def nose_kg() -> float:
    """Extra weight for both wings: strips of foam and cloth, against a nose with thinner plywood and carbon instead of glass."""
    length = t.HALF - CLOSED_FROM
    strip = 3e-3 * 60 + 2 * CLOTH["strip"] + 0.12 + 0.05                         # foam, cloth with as much resin, resin in the pores of the foam, glued edges
    nose = 680 * (NOSE_PLY - 2.0e-3) + (0.200 + 0.190) - 0.260
    return 2 * length * (NOSE["back"] * strip + NOSE["front"] * nose)


# ---------------------------------------------------------------- cables from the stick to the ailerons
CABLE_EA = 290e3                                                                # N, 3 mm steel cable of 7 x 19 wires, already stretched once. Careful value of my own
DRIVE = dict(crank=4.407 / 2.546, pull=6.78, balance=5.90, count=0.8)           # turns of the crank per turn of the aileron; m of cable from wheel to crank, and from crank to the middle of the balance cable; count: brackets, rods
CRANK_OLD, CRANK = 0.017, 0.098                                                 # m from the centre of the crank to the cable
HAND = 80.0                                                                     # N m/rad at each aileron from a firm hand on the stick, when the ailerons move against each other


def drive(radius=CRANK, stick_fixed=False) -> float:
    """Stiffness at one aileron, N m/rad: both ailerons in the same direction pull against each other; against each other they only meet the stick."""
    d = DRIVE
    return d["count"] * CABLE_EA * (1 / d["pull"] + (0 if stick_fixed else 1 / d["balance"])) * (radius * d["crank"]) ** 2


def flexibility(stiff=None, turn=1.0) -> dict:
    """Factor F of CAA report 45 (1955): twist per unit of torque put in at the wing tip, times chord squared, added up over the aileron, in feet and pounds. The report wants F * V2 below 200, V in mph."""
    y, ei, hold = _wing_parts()
    w, sink, twist = beams(y, [lambda a, e=e: turn * e(a) for e in ei], (2.100, 2.742), [(0, 0), (1, 0)], hold, 2 * len(y) * 2 - 2, [(1.0, x, a) for a in y[1:] for x in (2.100, 2.742)], stiff)
    push = sink(2.742, t.HALF) - sink(2.100, t.HALF)                                # a couple of 1 N m at the tip
    q = push / 0.642 / w**2
    ys = np.linspace(*AILERON["y"], 41)
    theta = np.array([twist(a) @ q for a in ys])
    f = float(np.trapezoid(theta, ys)) * b2.CHORD**2 * 1.3558 * 3.2808**3
    return dict(f=f, tip_deg_100=math.degrees(100 * theta[-1]), kt=math.sqrt(200 / f) * 1.609344 / 1.852)


def wing(balance=0.0, ahead=0.18, cable=0.0, fuel=0.0, spots=None, closed=True, aileron=AILERON) -> Shake:
    """One wing, held at the body and the strut. balance: 1 is enough weight ahead of the hinge to hold the aileron level. ahead: how far, m. spots: y of the weights, None = spread out."""
    y, ei, hold = _wing_parts()
    ys = np.linspace(t.ROOT_PIN + 0.13, t.HALF - 0.13, 20)
    dy = ys[1] - ys[0]
    rest = [(WING_KG_HALF * p * dy / (t.HALF - t.ROOT_PIN), x, a) for a in ys for p, x in ((0.34, 1.85), (0.36, 2.25), (0.30, 3.03))]             # nose, middle, rear
    rest += [(fuel / 6, 2.36 + dx, a) for a in (0.86, 1.36, 1.86) for dx in (-0.2, 0.2)] if fuel else []
    f, hx = aileron, AILERON["hinge"][0]
    lead = balance * f["kg"] * f["arm"] / ahead
    spots = AILERON_LINE if spots is None else spots
    moving = [(f["kg"] * p / len(AILERON_LINE), d, a) for a in AILERON_LINE for p, d in flap_points(f)] + [(lead / len(spots), -ahead, a) for a in spots]
    w, sink, twist = beams(y, ei, (2.100, 2.742), [(0, 0), (1, 0)], hold, 6, rest + [(kg, hx + d, a) for kg, d, a in moving], box if closed else None)
    n = len(w) + 1
    m, k = np.eye(n), np.diag([*w**2, cable])
    m[-1, -1] = sum(kg * d * d for kg, d, _ in moving)
    m[-1, :-1] = m[:-1, -1] = sum(kg * d * sink(hx + d, a) for kg, d, a in moving)
    b, mid = b2.CHORD / 2, b2.WING_LE + b2.CHORD / 2
    strips = []
    for a in ys:
        phi = np.zeros((3, n))
        phi[0, :-1], phi[1, :-1], phi[2, -1] = sink(2.36, a), twist(a), float(f["y"][0] < a < f["y"][1])
        strips.append((dy, b, (2.36 - mid) / b, (hx - mid) / b, phi, b3.lift_slope(b2.SPAN / b2.CHORD) / 2 / math.pi))
    return Shake(m, k, strips)


# ---------------------------------------------------------------- the whole tail in one model: rear body, tailplane, fin, struts, wires, elevators and rudder
STEEL_E, STEEL_G, WOOD_G = 205e9, 79e9, 0.6e9
WELL = 5780                                                                     # last body joint ahead of the tail wheel, where the body is still closed all round
FOOT, STRUT = (6470, 97, 1512), (0.020, 0.0009)
# tailplane beams: x, wide, high in mm and rods of 3 x 3 mm at each edge, stacked two high
OLD = dict(beams=((6400, 12, 58.8, 0), (6883, 14, 61.4, 0)), fin_bar=False, rudder=RUDDER_OLD)
NEW = dict(beams=((6400, 9, 58.8, 4), (6883, 10, 61.4, 4)), fin_bar=True, rudder=RUDDER)


def beam_stiff(wide, high, rods) -> float:
    """Second moment of area as if all spruce, m4."""
    return wide * high**3 / 12e12 + 2 * (ROD - 1) * rods * 9e-6 * ((high - 6) / 2000) ** 2
POST = [(6862, 0, 1400), (6857, 0, 1488), (6852, 0, 1584), (6845.8, 0, 1702), (6838, 0, 1850), (6822, 0, 2150), (6800, 0, 2560), (6778.6, 0, 2950), (6773, 0, 3050)]
FRONT_POST = [(5912.7, 0, 1690), (5993.5, 0, 1850), (6145.1, 0, 2150), (6352.2, 0, 2560), (6549.3, 0, 2950), (6604.8, 0, 3060)]
SPAR_Y = [0, 58, 240, 460, 680, 900, 1130, 1360, 1590, 1780]
SKINS = 2.2                                                                     # kg per metre of rear body: skins, cables, battery box. Tubes come from the frame
FIN = [(1.40, 6.925, 7.332), (1.75, 6.31, 7.316), (2.05, 6.05, 7.302), (2.35, 6.22, 7.287), (2.65, 6.40, 7.272), (2.95, 6.58, 7.258), (3.09, 6.66, 7.10)]   # height, front and rear edge, without the thin strake in front


class Tail:
    """Shapes of the tail with both controls held, cabin fixed. Then the controls are set free."""

    def __init__(self, n_modes=10, design=NEW):
        d = design
        self.p, self.k, self.m, self.at = [], [], [], {}
        tube_list = frame.tubes()
        U, L, left = lambda x: frame.on("U", x), lambda x: frame.on("L", x), frame.left
        body = frame.Model(tube_list)
        self.p = [tuple(q) for q in body.x]
        for (g, i, j, _), l in zip(body.members, body.length):
            q = frame.section(*frame.SIZES[g])
            self.beam(i, j, q["a"], q["i"], 2 * q["i"])
            for e in (i, j):
                self.load(e, 0.5 * q["a"] * l * frame.RHO * frame.MADE)
        tube = lambda od, w: (math.pi / 4 * (od**2 - (od - 2 * w) ** 2), math.pi / 64 * (od**4 - (od - 2 * w) ** 4))
        # tailplane: two spruce spars, ribs, front posts, bolted to the tail post behind
        for x, wide, high, rods in d["beams"]:
            i, wide, high = beam_stiff(wide, high, rods), wide / 1000, high / 1000
            for side in (1, -1):
                for y0, y1 in zip(SPAR_Y, SPAR_Y[1:]):
                    self.beam(self.node((x, side * y0, 1702)), self.node((x, side * y1, 1702)), wide * high, i, 0.25 * wide**3 * high, t.E_WOOD, WOOD_G)
        for y in SPAR_Y[1:]:
            for side in (1, -1):
                a, b = self.node((6400, side * y, 1702)), self.node((6883, side * y, 1702))
                self.beam(a, b, .004 * .08, .004 * .085**3 / 12, 2e-9, 8e9, 0.7e9)
        for side in (1, -1):
            foot = min((q for q in range(body.n) if self.p[q][1] * side > 0 and self.p[q][2] > 1570), key=lambda q: abs(self.p[q][0] - 6490))
            self.beam(foot, self.node((6400, side * 58, 1702)), *tube(.0222, .0015), 2 * tube(.0222, .0015)[1])
        self.beam(body.near((6845.8, 0, 1702)), self.node((6883, 0, 1702)), 3e-4, 6e-8, 6e-8)
        # fin: steel tubes; its front tube stands on a bar across the body, which has to be drawn
        for line, size in ((FRONT_POST, (.019, .0009)),):
            for a, b in zip(line, line[1:]):
                self.beam(self.node(a), self.node(b), *tube(*size), 2 * tube(*size)[1])
        post = [body.near(q) for q in POST[:4]]
        fs = frame.section(*frame.SIZES["fin post"])
        self.cut(body, "fin post", [self.node(q) for q in POST[4:]], fs)
        post += [self.node(q) for q in POST[4:]]
        for a, b in zip(post[4:8], [self.node(q) for q in FRONT_POST[1:5]]):
            self.beam(a, b, *tube(.013, .0009), 2 * tube(.013, .0009)[1])
        if d["fin_bar"]:
            for side in (1, -1):
                near = sorted((q for q in range(body.n) if self.p[q][1] * side > 0 and self.p[q][2] > 1610 and 5700 < self.p[q][0] < 6200), key=lambda q: self.p[q][0])
                for q in (near[0], near[-1]):
                    self.beam(self.node(FRONT_POST[0]), q, *tube(.0159, .0009), 2 * tube(.0159, .0009)[1])
        # struts below, wires above
        for foot, size in ((FOOT, STRUT),):
            for side in (1, -1):
                q = min(range(body.n), key=lambda q: math.dist(self.p[q], (foot[0], side * foot[1], foot[2])))
                for x, y, share in ((6400, 900, 0.83), (6883, 900, 0.17)):
                    self.rod(q, (x, side * y, 1702), tube(*size)[0] * STEEL_E * share, math.dist(foot, (6480, 900, 1647)) / 1000, np.subtract((6480, side * 900, 1647), self.p[q]))
        for side in (1, -1):
            for x, share in ((6400, 0.83), (6883, 0.17)):
                self.rod(self.node((6352.2, 0, 2560)), (x, side * 900, 1702), 0.5 * share * 0.6 * 190e9 * math.pi / 4 * .004**2, 1.19, (-80, side * 867, -813))
                self.rod(self.node((6800, 0, 2560)), (x, side * 900, 1702), 0.5 * share * 0.6 * 190e9 * math.pi / 4 * .004**2, 1.19, (-80, side * 867, -813))
        # weights that are not tubes
        for x0, x1 in zip((3600, 4100, 4600, 5150, 5780), (4100, 4600, 5150, 5780, 6680)):
            for x in (x0, x1):
                for line in "LU":
                    for q in (frame.on(line, x), left(frame.on(line, x))):
                        self.load(body.near(q), SKINS * (x1 - x0) / 1000 / 8)
        self.load(body.near(L(6104)), 3.0); self.load(body.near(left(L(6104))), 3.0); self.load(body.near(frame.TAIL_HINGE), 1.2); self.load(body.near(left(frame.TAIL_HINGE)), 1.2)
        for y in SPAR_Y[1:]:
            for side in (1, -1):
                self.load(self.node((6400, side * y, 1702)), 5.6 / 18); self.load(self.node((6883, side * y, 1702)), 4.6 / 18)
        for a, b in zip(post[4:], [self.node(q) for q in FRONT_POST[1:]]):
            self.load(a, 2.6 / 5); self.load(b, 3.6 / 5)
        self.post, self.front = post, [self.node(q) for q in FRONT_POST]
        self.n = len(self.p)
        self.p = np.array(self.p) / 1000
        # controls held: their weight belongs to the spar and the post behind which they hang
        self.pieces = []                                                        # (kg, metres behind the hinge, which control, row of the movement of that point)
        ys = np.linspace(0.10, 1.80, 12)
        for kg, dd in [(ELEVATOR["kg"] * p / 24, q) for p, q in flap_points(ELEVATOR)]:
            self.pieces += [(kg, dd, 0, self.tail_row(6.900 + dd, s * y)) for y in ys for s in (1, -1)]
        zs = np.linspace(1.48, 3.02, 12)
        for kg, dd in [(d["rudder"]["kg"] * p / 12, q) for p, q in flap_points(d["rudder"])]:
            self.pieces += [(kg, dd, 1, self.fin_row(self.hinge_x(z) + dd, z)) for z in zs]
        nd = 6 * self.n
        k, m = np.zeros((nd, nd)), np.zeros((nd, nd))
        for dofs, q in self.k:
            k[np.ix_(dofs, dofs)] += q
        for i, kg in self.m:
            m[range(6 * i, 6 * i + 3), range(6 * i, 6 * i + 3)] += kg
        m[range(nd), range(nd)] += np.tile([1e-4] * 3 + [1e-6] * 3, self.n)
        for kg, _, _, r in self.pieces:
            m += kg * np.outer(r, r)
        hold = [i for i in range(self.n) if 1.0 < self.p[i][0] < 3.15 and i < body.n]
        free = np.setdiff1d(np.flatnonzero(np.diag(k) > 0), [6 * i + j for i in hold for j in range(6)])
        low = np.linalg.inv(np.linalg.cholesky(m[np.ix_(free, free)]))
        w2, v = np.linalg.eigh(low @ k[np.ix_(free, free)] @ low.T)
        self.held = np.sqrt(np.maximum(w2[:n_modes], 0))
        self.shape = np.zeros((nd, n_modes))
        self.shape[free] = (low.T @ v)[:, :n_modes]

    def node(self, p) -> int:
        for i, q in enumerate(self.p):
            if math.dist(p, q) < 3:
                return i
        self.p.append(tuple(p))
        return len(self.p) - 1

    def load(self, i, kg):
        self.m.append((i, kg))

    def beam(self, i, j, a, inertia, twist, e=STEEL_E, g=STEEL_G):
        k, r, _ = b3s.beam_matrix(np.array(self.p[i]) / 1000, np.array(self.p[j]) / 1000, e, g, a, inertia, twist)
        self.k.append(([*range(6 * i, 6 * i + 6), *range(6 * j, 6 * j + 6)], r.T @ k @ r))

    def cut(self, body, group, nodes, q):
        """Replaces the long fin post by pieces between the ribs."""
        keep = [m for m, g in enumerate(body.groups) if g == group]
        for m in keep:
            dofs = list(body.dofs[m])
            self.k = [(d, k) for d, k in self.k if list(d) != dofs]
        chain = [body.near((6845.8, 0, 1702))] + nodes
        for a, b in zip(chain, chain[1:]):
            self.beam(a, b, q["a"], q["i"], 2 * q["i"])

    def rod(self, i, p, ea, length, way):
        j, u = self.node(p), np.array(way, float) / np.linalg.norm(way)
        r = np.concatenate([-u, u])
        self.k.append(([*range(6 * i, 6 * i + 3), *range(6 * j, 6 * j + 3)], ea / length * np.outer(r, r)))

    def tail_row(self, x, y):
        """Downward movement of a point of the tailplane plane."""
        r, s = np.zeros(6 * self.n), 1 if y >= 0 else -1
        ys = np.array(SPAR_Y) / 1000
        i = min(max(int(np.searchsorted(ys, abs(y))) - 1, 0), len(ys) - 2)
        f = (abs(y) - ys[i]) / (ys[i + 1] - ys[i])
        g = (x - 6.400) / 0.483
        ids = {tuple(np.round(p, 4)): q for q, p in enumerate(self.p)}
        for xs, part in ((6.400, 1 - g), (6.883, g)):
            for yy, share in ((ys[i], 1 - f), (ys[i + 1], f)):
                r[6 * ids[(round(xs, 4), round(s * yy, 4) + 0.0, 1.702)] + 2] -= part * share
        return r

    @staticmethod
    def hinge_x(z):
        return float(np.interp(z, [1.40, 1.88, 2.40, 2.95, 3.10], [6.8805, 6.8547, 6.8267, 6.797, 6.789]))

    def fin_row(self, x, z):
        """Movement to the right of a point of the fin plane."""
        r = np.zeros(6 * self.n)
        def along(ids, share):
            zz = [self.p[i][2] for i in ids]
            j = min(max(int(np.searchsorted(zz, z)) - 1, 0), len(zz) - 2)
            f = (z - zz[j]) / (zz[j + 1] - zz[j])
            xx = self.p[ids[j]][0] * (1 - f) + self.p[ids[j + 1]][0] * f
            return xx, [(ids[j], 1 - f), (ids[j + 1], f)]
        x0, back = along(self.post, 1)
        if z > 1.70:
            x1, front = along(self.front, 1)
            g = (x - x0) / (x0 - x1)
            for ids, part in ((back, 1 + g), (front, -g)):
                for i, s in ids:
                    r[6 * i + 1] += part * s
        else:
            for i, s in back:
                r[6 * i + 1] += s
                r[6 * i + 5] += s * (x - x0)
        return r

    def flutter(self, elevator_cable=0.0, rudder_cable=0.0, weights=()) -> Shake:
        """weights: (kg, metres ahead of the hinge, "elevator" or "rudder", y or z where it sits)."""
        q = self.shape.shape[1]
        n = q + 2
        pieces = list(self.pieces)
        for kg, ahead, which, where in weights:
            if which == "elevator":
                pieces += [(kg / 2, -ahead, 0, self.tail_row(6.900 - ahead, s * max(where, 1e-6))) for s in (1, -1)]
            else:
                pieces += [(kg, -ahead, 1, self.fin_row(self.hinge_x(where) - ahead, where))]
        m, k = np.zeros((n, n)), np.zeros((n, n))
        m[:q, :q] = np.eye(q)
        k[:q, :q] = np.diag(self.held**2)
        for j, (kg, d, c, r) in enumerate(pieces):
            a = r @ self.shape
            if j >= len(self.pieces):
                m[:q, :q] += kg * np.outer(a, a)
            m[q + c, :q] += kg * d * a
            m[:q, q + c] += kg * d * a
            m[q + c, q + c] += kg * d * d
        k[q, q], k[q + 1, q + 1] = elevator_cable, rudder_cable
        strips = []
        ys = np.linspace(0.13, 1.79, 12)
        b, mid = 0.473, 6.786
        for y in ys:
            for s in (1, -1):
                phi = np.zeros((3, n))
                front, rear = self.tail_row(6.4, s * y) @ self.shape, self.tail_row(6.883, s * y) @ self.shape
                phi[1, :q] = (rear - front) / 0.483
                phi[0, :q] = front + phi[1, :q] * (6.60 - 6.4)
                phi[2, q] = 1.0
                strips.append((ys[1] - ys[0], b, (6.60 - mid) / b, (6.900 - mid) / b, phi, b3.lift_slope(3.8) / 2 / math.pi))
        zz = np.linspace(1.45, 3.05, 17)
        for z in zz:
            c0, c1 = (float(np.interp(z, [w[0] for w in FIN], [w[i] for w in FIN])) for i in (1, 2))
            b, mid = (c1 - c0) / 2, (c0 + c1) / 2
            x0 = self.hinge_x(z)
            phi = np.zeros((3, n))
            here, ahead = self.fin_row(x0, z) @ self.shape, self.fin_row(x0 - 0.3, z) @ self.shape
            phi[1, :q] = (here - ahead) / 0.3
            xa = max(x0 - 0.25, c0)
            phi[0, :q] = here - phi[1, :q] * (x0 - xa)
            phi[2, q + 1] = 1.0
            strips.append((zz[1] - zz[0], b, (xa - mid) / b, max(-0.95, (x0 - mid) / b), phi, b3.lift_slope(1.55) / 2 / math.pi))
        return Shake(m, k, strips)


def balance_weights(surface: dict, ahead: float, part=1.0) -> float:
    """kg at this distance ahead of the hinge that hold the surface level."""
    return part * surface["kg"] * surface["arm"] / ahead


# where the weights sit: metres ahead of the hinge, place along the hinge
PART = dict(aileron=1.15)                          # 15 % more weight than level needs: helps when a hand holds the stick
HORNS = dict(aileron=(0.38, 5.91), elevator=(0.454, 1.874), rudder=(0.327, 3.04))
ELEVATOR_WIDE = 1.05                              # 5 cm more at each tip and the glass fibre of the horn
TOP, NEVER, DIVE = 112.0, 130.0, 145.0            # kt: full power in level flight, red line, speed the structure is made for. Old US rules: red line at most 0.9 of the dive speed, no flutter below 1.2 of it
AIM = 1.2 * DIVE
VARIATIONS = {"as calculated": {}, "less damping": dict(damping=0.004), "a fifth more air force": dict(lift=1.2), "a quarter less stiffness": dict(stiff=0.75), "at 3,000 m": dict(rho=0.74)}


def vary(s: Shake, controls: int, damping=0.01, lift=1.0, stiff=1.0, rho=1.0) -> Shake:
    s.d = s.d * damping / DAMPING
    s.c0, s.c1 = lift * s.c0, lift * s.c1
    s.k = s.k.copy()
    n = s.n - controls
    s.k[:n, :n] *= stiff
    s.rho = rho * RHO0
    return s


TAIL_CABLES = ((0, 0), (600, 600), (3000, 0), (0, 3000))


def wing_speed(balanced=True, closed=True, radius=CRANK, **v) -> float:
    """Lowest speed over every stiffness that the aileron drive can have: stick free or held by hand, and both ailerons against each other."""
    ahead, y = HORNS["aileron"]
    return min(vary(wing(PART["aileron"] if balanced else 0.0, ahead, c, 0.0, (y - 0.03,), closed, AILERON if balanced or closed else AILERON_FIRST), 1, **v).speed(112, 4)[0] for c in (0.0, HAND / 2, HAND, drive(radius), 3 * drive(radius))) / KT


def tail_speed(design=NEW, part=(1.0, 1.0), **v) -> float:
    tail = Tail(design=design)
    w = []
    if part[0]:
        w.append((balance_weights(ELEVATOR, HORNS["elevator"][0], part[0] * ELEVATOR_WIDE), HORNS["elevator"][0], "elevator", 1.80))
    if part[1]:
        w.append((balance_weights(design["rudder"], HORNS["rudder"][0], part[1]), HORNS["rudder"][0], "rudder", HORNS["rudder"][1]))
    return min(vary(tail.flutter(a, b, w), 2, **v).speed(112, 8)[0] for a, b in TAIL_CABLES) / KT


def _job(a):
    kind, args, v = a
    return (wing_speed if kind == "wing" else tail_speed)(*args, **v)


def study(pool=None) -> dict:
    jobs = [("wing", (b, b, r), v) for b, r in ((True, CRANK), (False, CRANK_OLD)) for v in VARIATIONS.values()] + [("tail", (), v) for v in VARIATIONS.values()] + [("tail", (OLD, (0, 0)), {}), ("tail", (OLD,), {}), ("tail", (NEW, (0, 0)), {}), ("wing", (True, False), {}), ("wing", (True, True, CRANK_OLD), {}), ("wing", (False, True), {})]
    r = [float(x) for x in (pool.map if pool else map)(_job, jobs)]
    n = len(VARIATIONS)
    return dict(never=NEVER, dive=DIVE, aim=AIM, top=TOP, wing=dict(zip(VARIATIONS, r)), wing_before=dict(zip(VARIATIONS, r[n:])), tail=dict(zip(VARIATIONS, r[2 * n:])),
                before=r[3 * n], only_weights=r[3 * n + 1], only_beams=r[3 * n + 2], wing_open=r[3 * n + 3], wing_small_crank=r[3 * n + 4], wing_no_weight=r[3 * n + 5],
                twist=dict(before=flexibility()["kt"], now=flexibility(box)["kt"], factor_before=flexibility()["f"], factor=flexibility(box)["f"], stiff=box(4.0) / 1000, kg=nose_kg()), drive=dict(before=drive(CRANK_OLD), now=drive(), held=drive(stick_fixed=True)), hz_before=float(Tail(design=OLD).held[0] / 2 / math.pi), hz=float(Tail().held[0] / 2 / math.pi),
                kg={n: balance_weights(q, HORNS[n][0]) * PART.get(n, 1.0) * f for n, q, f in (("aileron", AILERON, 2), ("elevator", ELEVATOR, ELEVATOR_WIDE), ("rudder", RUDDER, 1))})


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor() as pool:
        for k, v in study(pool).items():
            print(k, {a: round(b, 1) for a, b in v.items()} if isinstance(v, dict) else round(v, 1))
