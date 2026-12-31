"""The tail wheel of B3: a folding leg on a spring and damper, a strut that locks past its straight line, and a wheel that can turn.
A first sizing for an engineer to check, not a proof.

Side view in millimetres: x aft from the nose, z up. The leg turns about HINGE; an angle of 0 is the leg down with no weight on it, positive is
wheel up. The damper hangs from TOP on the frame. A short link on the leg joins its lower end. Leg down: link and damper stand almost in one
line, with the knee between them a little past straight, so weight on the wheel presses the link harder against its stop. To fold, a cable
turns the link the other way.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from . import b3s, land as b2, tough as t
from .core import G

HINGE, TOP, ELBOW = (5880.0, 1478.0), (6120.0, 1600.0), (6290.0, 1255.0)     # leg hinge, upper end of the damper, link hinge on the leg
HUB, RADIUS, SWIVEL_X = (6420.0, 1084.0), 130.0, 6340.0                       # wheel centre with no weight on it, tyre 260 x 80 mm, upright axis the wheel turns about
DAMPER, STROKE = 267.0, 89.0                                                  # a size sold for downhill bicycles and small off-road vehicles
PAST = 7.0                                                                    # mm the knee stands past the straight line
HUB_FOLDED_Z = 1478.0
SPRING, PRELOAD, DAMP, BLOW = 100e3, 600.0, 10000.0, 17000.0                  # N/m, N, N per m/s, N: all at the damper
STOP_LEN, STOP_K = 0.040, 500e3                                               # rubber at the end of the stroke
MOVING = 9.0                                                                  # kg that swing up and down with the wheel, seen at the wheel
TURN_INERTIA = 1733.0                                                         # kg m2, nose up and down, from the weights in frame.py
PIN = (29.0, 8.0)                                                             # mm: lock pin of the swivel, its distance from the upright axis and its diameter. A spring pushes it in, a small lever pulls it out
TILT = 12.6                                                                   # degrees nose up with all three wheels on the ground


def turn(p, angle, o=HINGE) -> np.ndarray:
    c, s = math.cos(angle), math.sin(angle)
    x, z = p[0] - o[0], p[1] - o[1]
    return np.array([o[0] + c * x - s * z, o[1] + s * x + c * z])


def knee(elbow, link, side) -> np.ndarray:
    """The point that is one damper length from TOP and one link length from the elbow. side -1: locked, 1: folded."""
    d = np.array(TOP) - elbow
    far = float(np.linalg.norm(d))
    u, h = d / far, (link**2 + far**2 - DAMPER**2) / (2 * far)
    if link**2 < h**2:
        raise ValueError("the strut cannot reach")
    return elbow + u * h + side * np.array([-u[1], u[0]]) * math.sqrt(link**2 - h**2)


def _link() -> float:
    far = math.dist(TOP, ELBOW)
    return math.hypot(far - math.sqrt(DAMPER**2 - PAST**2), PAST)


LINK = _link()
KNEE = knee(np.array(ELBOW), LINK, -1)
LINK_ANGLE = math.atan2(KNEE[1] - ELBOW[1], KNEE[0] - ELBOW[0])
FOLD = math.asin((HUB_FOLDED_Z - HINGE[1]) / math.dist(HUB, HINGE)) - math.atan2(HUB[1] - HINGE[1], HUB[0] - HINGE[0])


def locked(angle) -> dict:
    """Strut with the lock closed. arm: distance from the elbow to the line of the damper, mm. Positive keeps the link on its stop."""
    elbow = turn(ELBOW, angle)
    k = elbow + LINK * np.array([math.cos(LINK_ANGLE + angle), math.sin(LINK_ANGLE + angle)])
    line = np.array(TOP) - k
    long = float(np.linalg.norm(line))
    u = line / long
    cross = lambda r: r[0] * u[1] - r[1] * u[0]
    return dict(knee=k, elbow=elbow, stroke=DAMPER - long, arm=cross(k - elbow), lever=cross(k - np.array(HINGE)), hub=turn(HUB, angle), u=u)


def folding(angle) -> dict:
    """Lock open, damper at its full length: where the knee is while the leg swings up. The leg sets the link."""
    elbow = turn(ELBOW, angle)
    k = knee(elbow, LINK, 1)
    return dict(knee=k, elbow=elbow, hub=turn(HUB, angle), link=math.atan2(k[1] - elbow[1], k[0] - elbow[0]))


@lru_cache(None)
def travel() -> tuple:
    """Upward movement of the wheel (m, square to the ground with the tail down) against damper stroke (m)."""
    n = np.array([-math.sin(math.radians(TILT)), math.cos(math.radians(TILT))])
    a = np.arange(0, 0.45, 0.003)
    q = [locked(v) for v in a]
    return np.array([float((v["hub"] - np.array(HUB)) @ n) / 1000 for v in q]), np.array([v["stroke"] / 1000 for v in q]), a


def static_load(m=t.FULL) -> float:
    """N on the tail wheel when parked, for the loading with the centre of mass furthest back."""
    return m * G * 0.178


def rest(load=None) -> dict:
    """Parked: how far the wheel moves up under its load, and the nose-up angle of the aircraft."""
    w, s, a = travel()
    load = static_load() if load is None else load
    lift = np.interp(load, (PRELOAD + SPRING * s) * np.gradient(s, w), w)
    angle = float(np.interp(lift, w, a))
    hub = turn(HUB, angle)
    tilt = math.radians(TILT)
    for _ in range(5):
        x, z = hub[0] + RADIUS * math.sin(tilt), hub[1] - RADIUS * math.cos(tilt)
        tilt = math.atan2(z - 1000 * t.GROUND, x - 1000 * t.MAIN_X)
    return dict(up=1000 * float(lift), angle=angle, point=(x / 1000, z / 1000), nose_up=math.degrees(tilt))


def landing(sink, m=t.FULL, tail_first=False, dt=2e-5, legs=t.GEAR_NEW) -> dict:
    """The whole aircraft comes down flat on three wheels, or on the tail wheel first. It can sink and pitch. The lift carries two thirds of the weight.
    The main wheels stand in front of the centre of mass, so they throw the tail down: that is what makes it hard for the small wheel."""
    w, s, _ = travel()
    ratio = np.gradient(s, w)
    front, back = 0.90, 4.01                                                   # m along the ground from the centre of mass to the main wheels and the tail wheel, tail down
    gap = 0.25 if tail_first else 0.0
    body = pitch = v_pitch = tail = 0.0
    v_body, main, v_main, v_tail = -sink, gap, -sink, -sink
    peak = dict(wheel=0.0, damper=0.0, stroke=0.0)
    full = legs["up"] + legs["down"]
    for _ in range(int(0.5 / dt)):
        x, v = main - gap - body - pitch * front, v_main - v_body - v_pitch * front
        f = legs["preload"] + (legs["spring"] if x >= 0 else 1e6) * x + (min(legs["blow"], legs["damp"] * v) if v > 0 else max(-0.8 * legs["blow"], 1.6 * legs["damp"] * v))
        over = x - (full - legs["stop_len"])
        f += legs["stop_k"] * over * (1 if v > 0 else 0.4) if over > 0 else 0
        f += 4e6 * (x - full) if x > full else 0
        x, v = tail - body + pitch * back, v_tail - v_body + v_pitch * back
        k = np.interp(x, w, ratio)
        d, vd = (np.interp(x, w, s) if x > 0 else x * k), v * k
        q = PRELOAD + (SPRING if d >= 0 else 3e6) * d + (min(BLOW, DAMP * vd) if vd > 0 else max(-BLOW, 1.6 * DAMP * vd))
        over = d - (STROKE / 1000 - STOP_LEN)
        q += STOP_K * over * (1 if vd > 0 else 0.4) if over > 0 else 0
        q += 2e7 * (d - STROKE / 1000) if d > STROKE / 1000 else 0
        up, ground = q * k, max(0.0, -tail * 110e3)
        v_body += ((2 * f + up) / m - G / 3) * dt
        v_pitch += (2 * f * front - up * back) / TURN_INERTIA * dt
        v_main += ((max(0.0, -main * 150e3) - f) / t.UNSPRUNG - G) * dt
        v_tail += ((ground - up) / MOVING - G) * dt
        body += v_body * dt; pitch += v_pitch * dt; main += v_main * dt; tail += v_tail * dt
        peak = dict(wheel=max(peak["wheel"], ground), damper=max(peak["damper"], q), stroke=max(peak["stroke"], d))
    return dict(wheel=float(peak["wheel"]), damper=float(peak["damper"]), stroke=1000 * float(peak["stroke"]), up=1000 * float(np.interp(peak["stroke"], s, w)), bottoms=bool(peak["stroke"] > STROKE / 1000))


# ---------------------------------------------------------------- loads on the wheel, in use. The breaking load is 1.5 times this
@lru_cache(None)
def cases() -> dict:
    """name -> angle of the leg, force (aft, right, up) in N, point it acts on, factor for the check that nothing stays bent."""
    soft, hard = landing(t.SINK, t.LONG_MASS), landing(t.HARD_SINK)
    w, _, a = travel()
    still = static_load(t.LONG_MASS)
    rest_angle, c, q = rest(still)["angle"], math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
    low = float(np.interp(soft["up"] / 1000, w, a))
    f = soft["wheel"]
    on_ground = lambda aft, side, up: (aft * c - up * q, side, aft * q + up * c)
    first = max(1.0, hard["wheel"] / f)
    out = {"hard landing on three wheels": (low, on_ground(0, 0, f), "ground", first), "hard landing, wheel spins up": (low, on_ground(0.25 * f, 0, f), "ground", first),
           "wheel hits a step": (rest_angle, on_ground(f * math.sqrt(0.5), 0, f * math.sqrt(0.5)), "axle", 1.0), "pulled backwards over a stone": (rest_angle, on_ground(-still, 0, still), "axle", 1.0)}
    for s, n in ((1, "right"), (-1, "left")):
        out[f"tail swings to the {n}"] = (rest_angle, on_ground(0, s * still, still), "ground", 1.0)
    return out


def ground_point(angle) -> np.ndarray:
    hub, r = turn(HUB, angle), math.radians(TILT)
    return np.array([hub[0] + RADIUS * math.sin(r), hub[1] - RADIUS * math.cos(r)])


def on_frame(angle, force, where) -> dict:
    """What the leg does to the frame: the pull or push at TOP and at the two ends of the hinge (HINGE_Y each side). Newton, x aft, y right, z up."""
    q = locked(angle)
    p = q["hub"] if where == "axle" else ground_point(angle)
    f = np.array(force, float)
    arm = np.array([p[0] - HINGE[0], 0, p[1] - HINGE[1]]) / 1000
    m = np.cross(arm, f)                                                       # about the middle of the hinge
    push = -m[1] / (q["lever"] / 1000)                                         # the damper takes all of the moment about the hinge
    d = push * np.array([q["u"][0], 0, q["u"][1]])
    m = m - np.cross(np.array([TOP[0] - HINGE[0], 0, TOP[1] - HINGE[1]]) / 1000, d)
    rest_f, wide = f - d, 2 * HINGE_Y / 1000
    ends = {}
    for s in (1, -1):
        ends[s] = np.array([rest_f[0] / 2 - s * m[2] / wide, rest_f[1] / 2, rest_f[2] / 2 + s * m[0] / wide])
    return dict(damper=push, top=d, ends=ends)


HINGE_Y = 90.0


# ---------------------------------------------------------------- the leg itself: two side tubes that stay clear of the damper and the link
STRONG, YIELD = 552e6, 517e6                                                  # welded 4130, as in frame.py
BAR_STRONG, BAR_YIELD = 1034e6, 910e6                                         # 4130 bar, hardened to 150,000 psi. Not welded
SIZES = {"hinge tube": (1.25, .058), "upper side tube": (0.75, .083), "lower side tube": (0.75, .083), "cross tube": (0.625, .028), "diagonal": (0.625, .028), "web tube": (0.75, .058)}      # inches, sizes sold
HEAD_TOP, HEAD_LOW, BEND_X, CROSS_X, LOW_CORNER = 1288.0, 1217.0, 6205.0, 6100.0, (6175.0, 1245.0)
HEAD_Y = 25.0                                                                 # mm: the side tubes run along both sides of the head, so that the bolt of the link has room between them
STEM = (28.6, 11.0)                                                           # mm, the hollow pin the wheel turns on
BLADE = (5.0, 45.0, 45.5)                                                     # mm: thickness and width of one fork side, and its distance from the middle
PLATE = (5.0, 32.0, 10.0)                                                     # mm: thickness and height of one side of the link, and its distance from the middle
HEEL, BOLT = 34.0, 12.0                                                       # mm: elbow to the stop; bolts of the damper and the elbow
SAME = dict(area=2e-3, i=2e-6, j=4e-6)                                         # head, crown and lugs: much stiffer than the tubes


def upper_z(x) -> float:
    return HINGE[1] + (x - HINGE[0]) * (HEAD_TOP - 11 - HINGE[1]) / (SWIVEL_X - 20 - HINGE[0])


def leg_parts() -> list:
    """Each side is a flat truss. The lower tube has a corner, LOW_CORNER, because the force in the hinge points steeply down there."""
    h = lambda y: (HINGE[0], y, HINGE[1])
    out = [("hinge tube", h(53), h(43)), ("hinge tube", h(43), h(-43)), ("hinge tube", h(-43), h(-53)),
           ("cross tube", (CROSS_X, 42, upper_z(CROSS_X)), (CROSS_X, -42, upper_z(CROSS_X))), ("diagonal", h(43), (CROSS_X, -42, upper_z(CROSS_X)))]
    top, low, elbow = (SWIVEL_X, 0, HEAD_TOP - 11), (SWIVEL_X, 0, HEAD_LOW + 9), (ELBOW[0], 0, ELBOW[1])
    for s in (1, -1):
        a, b, c = (CROSS_X, s * 42, upper_z(CROSS_X)), (BEND_X, s * 41.5, upper_z(BEND_X)), (SWIVEL_X - 12, s * HEAD_Y, upper_z(SWIVEL_X - 12))
        out += [("upper side tube", h(s * 43), a), ("upper side tube", a, b), ("upper side tube", b, c), ("", c, top)]
        corner, end = (LOW_CORNER[0], s * 41.5, LOW_CORNER[1]), (SWIVEL_X - 12, s * HEAD_Y, HEAD_LOW + 9)
        out += [("lower side tube", h(s * 43), corner), ("lower side tube", corner, end), ("", end, low), ("web tube", corner, b), ("web tube", b, end)]
    return out + [("", low, top), ("", low, (SWIVEL_X, 0, HEAD_LOW)), ("", top, elbow), ("", elbow, (KNEE[0], 0, KNEE[1]))]


def leg_stress() -> dict:
    """group -> highest share of the strength used, breaking and lasting bend, over all cases."""
    from .frame import used, yields, section
    E, S = 205e9, 79e9
    parts, nodes = leg_parts(), []
    def node(p):
        for i, q in enumerate(nodes):
            if math.dist(p, q) < 0.5:
                return i
        nodes.append(p)
        return len(nodes) - 1
    ends = [(g, node(a), node(b)) for g, a, b in parts]
    k = np.zeros((6 * len(nodes),) * 2)
    keep = []
    for g, a, b in ends:
        q = section(*SIZES[g]) if g else None
        km, rot, l = b3s.beam_matrix(np.array(nodes[a]) / 1000, np.array(nodes[b]) / 1000, E, S, *((q["a"], q["i"], 2 * q["i"]) if g else SAME.values()))
        dof = [*range(6 * a, 6 * a + 6), *range(6 * b, 6 * b + 6)]
        k[np.ix_(dof, dof)] += rot.T @ km @ rot
        keep.append((g, dof, km @ rot, l, q))
    find = lambda p: node(p)
    ends_h = [find((HINGE[0], s * 53, HINGE[1])) for s in (1, -1)]
    knee_n = find((KNEE[0], 0, KNEE[1]))
    low = find((SWIVEL_X, 0, HEAD_LOW))
    fixed = [6 * n + i for n in ends_h for i in (0, 2)] + [6 * ends_h[0] + 1]
    out = {}
    for name, (angle, force, where, first) in cases().items():
        q = locked(angle)
        u = turn(q["u"], -angle, (0, 0))                                       # the damper direction seen from the leg
        f3 = np.array(force)
        aft, up = turn((f3[0], f3[2]), -angle, (0, 0))
        f3 = np.array([aft, f3[1], up])
        p = q["hub"] if where == "axle" else ground_point(angle)
        p = turn(p, -angle)
        load = np.zeros(6 * len(nodes))
        arm = (np.array([p[0], 0, p[1]]) - np.array(nodes[low])) / 1000
        load[6 * low:6 * low + 3] += f3
        load[6 * low + 3:6 * low + 6] += np.cross(arm, f3)
        # the damper pushes back along u until the moment about the hinge is zero
        push = on_frame(angle, force, where)["damper"]
        load[6 * knee_n:6 * knee_n + 3] -= push * np.array([u[0], 0, u[1]])
        free = np.setdiff1d(np.arange(len(load)), fixed)
        d = np.zeros(len(load))
        d[free] = np.linalg.solve(k[np.ix_(free, free)], load[free])
        for g, dof, km, l, s in keep:
            if not g:
                continue
            e = km @ d[dof]
            bend = max(math.hypot(e[4], e[5]), math.hypot(e[10], e[11]))
            tw_ = abs(e[3])                                                    # twist counts with bending: sqrt(M2 + 0.75 T2)
            m = math.hypot(bend, 0.87 * tw_)
            for kind, v in (("breaks", used(s, l, e[6], m)), ("bends", first * yields(s, e[6], m))):
                if v > out.get(g, (0,))[0]:
                    out[g] = (float(v), kind, name)
    return out


def leg_kg() -> float:
    from .frame import section
    return sum(section(*SIZES[g])["a"] * math.dist(a, b) / 1000 * 7850 for g, a, b in leg_parts() if g)


def small_parts() -> dict:
    """Hand formulas for the pins and plates. 1.0: at the limit. Each with 1.5 to breaking and, for the hardest landing, no lasting bend."""
    out = {}
    def note(name, stress, strong, bend, first):
        v = max(1.5 * stress / strong, first * stress / bend) * 1e6              # stress in N per mm2
        out[name] = max(out.get(name, 0.0), float(v))
    d, bore = STEM
    z_stem = math.pi * (d**4 - bore**4) / 32 / d
    for angle, force, where, first in cases().values():
        q, f = locked(angle), np.array(force)
        p = q["hub"] if where == "axle" else ground_point(angle)
        low = turn((SWIVEL_X, HEAD_LOW), angle)
        arm = np.array([p[0] - low[0], 0, p[1] - low[1]])
        m = np.cross(arm, f)
        note("swivel pin", math.hypot(m[0], m[1]) / z_stem, BAR_STRONG, BAR_YIELD, first)
        note("lock pin of the swivel, pushed sideways", abs(f[1]) * abs(p[0] - low[0]) / PIN[0] / (math.pi * PIN[1]**2 / 4), 0.6 * BAR_STRONG, 0.6 * BAR_YIELD, first)
        push = on_frame(angle, force, where)["damper"]
        note("bolts of the damper, 12 mm, held on both sides", abs(push) / 2 / (math.pi * BOLT**2 / 4), 0.6 * BAR_STRONG, 0.6 * BAR_YIELD, first)
        t_, h, y = PLATE
        moment = abs(push) * abs(q["arm"])                                     # at the elbow, taken by the heel
        area, z = 2 * t_ * (h - BOLT), 2 * t_ * (h**3 - BOLT**3) / 6 / h
        note("link", abs(push) / area + moment / z, STRONG, YIELD, first)
        fold = math.pi**2 * 205e3 * (h * t_**3 / 12) / (LINK / 2) ** 2         # one side, tied to the other in the middle
        out["link folds sideways"] = max(out.get("link folds sideways", 0), 1.5 * max(push, 0) / 2 / fold)
        stop = moment / HEEL
        note("stop", stop / (2 * t_ * 12.0), 1.5 * STRONG, 1.5 * YIELD, first)
        # fork: sideways force bends the two sides like a gate, the rest is push and pull
        tb, w, y = BLADE
        tall = HEAD_LOW - 8 - HUB[1]
        side_m = abs(f[1]) * RADIUS if where == "ground" else 0.0
        couple = (abs(f[1]) * tall / 2 + side_m) / (2 * y)
        sway = abs(f[1]) / 2 * tall / 2
        fore = math.hypot(f[0], 0) * tall / 2
        note("fork", (abs(f[2]) / 2 + couple) / (tb * w) + sway / (w * tb**2 / 6) + fore / (tb * w**2 / 6), STRONG, YIELD, first)
        end = max(np.linalg.norm(e) for e in on_frame(angle, force, where)["ends"].values())
        note("hinge bolts, 12 mm", end / (math.pi * BOLT**2 / 4), 0.6 * BAR_STRONG, 0.6 * BAR_YIELD, first)
    return out


# ---------------------------------------------------------------- folding it: one cable that first opens the lock and then lifts the leg
PULLEY, GUIDE, HORN = (6085.0, 1588.0), (6150.0, 1180.0), (42.0, -8.0)       # pulley on the frame, guide on the leg; where the cable holds the link: mm from the elbow, degrees from the link
ELBOW_SPRING = (1.5, 2.5)                                                     # Nm, coil spring that pushes the link to its stop: locked, folded
RUB = 0.25                                                                    # share of every force lost by rubbing, own guess for greased bushes and one pulley
WINCH = (18.0, 80.0)                                                          # mm: radius of the drum, length of the crank
CABLE_DRAG = 12.0                                                             # N, to pull the slack cable and the winch drum along when the leg falls out
WHEEL_AREA = 0.045                                                            # m2, drag area of wheel, fork and leg in the wind, own estimate
WEIGHTS = {                                                                   # kg; second: (x, z) of the parts that move with the leg
    "leg with hinge, head and lugs": (2.55, (6150.0, 1330.0)), "fork and swivel pin": (1.15, (6365.0, 1170.0)), "bearings, friction discs and lock pin of the swivel": (0.30, (6340.0, 1250.0)),
    "wheel, tyre and axle": (2.30, HUB), "link, stop, latch and spring": (0.60, (6275.0, 1310.0)), "damper with steel spring": (1.45, None),
    "cable, pulleys and hand winch": (0.70, None), "lever and cable of the lock pin": (0.20, None), "two switches and wire of the lock lamp": (0.15, None), "tub around the folded wheel": (0.70, None), "two doors with spring and strap": (0.45, None), "tail skid, a tube": (0.40, None)}
OLD_KG = 7.5                                                                  # kg of the parts these replace, as they were drawn: leg, wheel, axle, tub, doors, skid


def total_kg() -> float:
    return sum(v[0] for v in WEIGHTS.values())


@lru_cache(None)
def fold_path(n=111) -> tuple:
    """Lock open, damper at full length. The link angle, seen from the leg, sets everything. Returns link angles and leg angles, radians."""
    q = folding(FOLD)
    end = (q["link"] - FOLD) % (2 * math.pi)
    link, leg, a = np.linspace(LINK_ANGLE, end, n), [], 0.0
    gap = lambda th, a: math.dist(TOP, turn(ELBOW, a) + LINK * np.array([math.cos(th + a), math.sin(th + a)])) - DAMPER
    for th in link:
        for _ in range(30):
            step = gap(th, a) / ((gap(th, a + 1e-6) - gap(th, a - 1e-6)) / 2e-6)
            a -= step
            if abs(step) < 1e-11:
                break
        leg.append(a)
    return link, np.array(leg)


def _weight_moment(a) -> float:
    """Nm about the hinge that pulls the leg down."""
    return sum(kg * G * (turn(p, a)[0] - HINGE[0]) / 1000 for kg, p in WEIGHTS.values() if p)


def pull() -> dict:
    """Pull in the cable over the whole fold, and how much cable the winch has to take in."""
    link, leg = fold_path()
    long = []
    for th, a in zip(link, leg):
        guide, h = turn(GUIDE, a), th + math.radians(HORN[1])
        long.append(math.dist(PULLEY, guide) + math.dist(guide, turn((ELBOW[0] + HORN[0] * math.cos(h), ELBOW[1] + HORN[0] * math.sin(h)), a)))
    per = -np.gradient(np.array(long), link) / 1000
    spring = np.linspace(*ELBOW_SPRING, len(link))
    need = np.array([_weight_moment(a) for a in leg]) * np.gradient(leg, link) + spring
    force = need / per * (1 + RUB)
    return dict(start=float(force[0]), most=float(force.max()), cable=float(long[0] - long[-1]), hand=float(force.max() * WINCH[0] / WINCH[1]), turns=float((long[0] - long[-1]) / (2 * math.pi * WINCH[0])), always_pulls=bool(per.min() > 0))


def drop_out(speed) -> float:
    """Cable let go: lowest ratio, over the whole way down, of what moves the leg down (weight, spring) to what holds it back (wind at this speed in m/s, rubbing, cable)."""
    link, leg = fold_path()
    out = 9e9
    for th, a, ratio, s in zip(link, leg, np.gradient(leg, link), np.linspace(*ELBOW_SPRING, len(link))):
        if a < math.radians(0.5):
            continue                                                           # the last bit is the lock: see lock_closes
        down = _weight_moment(a) + s / ratio
        out_in_wind = min(1.0, (HINGE[1] - 130 - turn(HUB, a)[1] + RADIUS) / 260)             # share of the wheel already below the belly
        drag = 0.5 * 1.225 * speed**2 * WHEEL_AREA * max(0.0, out_in_wind) * (HINGE[1] - turn(HUB, a)[1]) / 1000
        out = min(out, down / (drag + RUB * down + CABLE_DRAG * 0.29))
    return float(out)


def lock_closes() -> float:
    """The knee has to pass its straight line, where the damper pushes the leg a hair lower. Work of the spring on that last bit over the work it needs."""
    straight = math.atan2(TOP[1] - ELBOW[1], TOP[0] - ELBOW[0])
    lift = (math.sqrt(DAMPER**2 - PAST**2) + math.sqrt(LINK**2 - PAST**2))
    lift = DAMPER + LINK - lift                                                # mm the elbow has to come up again
    arm = math.dist(ELBOW, HINGE) / 1000
    work = _weight_moment(0) / arm * lift / 1000
    return float(ELBOW_SPRING[0] * (straight - LINK_ANGLE) * (1 - RUB) / work)

TWIST_MOST = 0.25 * PIN[0] / 1000 * math.pi * PIN[1]**2 * 0.6 * BAR_STRONG / 1e6 / 1.5           # Nm the pin may take, with 1.5 to breaking


def fastest_to_lock() -> float:
    """m/s: above this speed the wind holds the wheel back, so it hangs a little short of its lock."""
    return max(v for v in np.arange(20, 80, .5) if drop_out(v) >= 1)


def simulator() -> dict:
    """What the flight simulator needs: lowest point of the wheel with no weight on it, force and damping at the wheel every 10 mm of its travel, and the points of the linkage in metres."""
    w, s, _ = travel()
    ratio, at = np.gradient(s, w), np.arange(0, float(w[-1]), .01)
    tilt = math.radians(TILT)
    return dict(point=[round((HUB[0] + RADIUS * math.sin(tilt)) / 1000, 4), round((HUB[1] - RADIUS * math.cos(tilt)) / 1000, 4)],
                force=[round(float(np.interp(x, w, (PRELOAD + SPRING * s) * ratio))) for x in at], damp=[round(float(np.interp(x, w, DAMP * ratio**2))) for x in at], most=[round(float(np.interp(x, w, BLOW * ratio))) for x in at],
                hinge=HINGE, top=TOP, elbow=ELBOW, knee=[round(float(v), 2) for v in KNEE], hub=HUB, swivel=SWIVEL_X, trail=(HUB[0] - SWIVEL_X) / 1000, hold=round(TWIST_MOST), damper=DAMPER, fold=round(math.degrees(FOLD), 2), out=float(fastest_to_lock()), link=110.2)
