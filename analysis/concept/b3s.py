"""B3-S: version B3 on two floats that come off again. A first study by hand formulas and published tank tests.

The float is NACA model 57-B-5, tested for light twin-float seaplanes: NACA TN 716 (shape, water and air drag) and TN 1524 (how to use it).
Axes as in land.py: x aft from the propeller, y right, z up from the ground on which the wheels would stand. Metres and kilograms.
An aircraft engineer and a float builder have to redo all of this before anyone builds it.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from . import b3, b3plus as plus, land as b2, tough as t
from .core import G, KT, climb_rate, drag, isa_density, speed_at_power, stall_speed, thrust

M = t.FULL                                   # full weight on floats, the same as on wheels
WATER = 1000.0                               # kg/m3, lake
# ---------------------------------------------------------------- the tested float, all lengths in beams b (over the spray strips)
FORE, AFT, DEPTH, STEP, RISE, TAIL_UP = 4.18, 3.37, 0.9156, 0.068, 25.0, 7.0
LENGTH = FORE + AFT
VOLUME = 3.25                                # b3, TN 1524
CG_AHEAD = 0.361                             # centre of mass this far ahead of the step in the tests
RESERVE = 0.80                               # each float carries half the weight plus this much, FAR 23.751
# TN 1524, figures 8 and 9: load / resistance (air drag of the float included) against sqrt(load coefficient) / speed coefficient
PLANE_X = np.array([0, .02, .04, .05, .06, .07, .08, .09, .10, .12, .14, .16, .18, .20, .22, .24])
PLANE_6 = np.array([.02, .45, 1.05, 1.6, 2.2, 2.85, 3.5, 4.1, 4.5, 4.9, 5.1, 5.45, 5.7, 5.7, 5.45, 5.05])
PLANE_8 = np.array([.02, .25, .80, 1.15, 1.6, 2.15, 2.8, 3.4, 4.0, 4.75, 5.25, 5.45, 5.55, 5.6, 5.55, 5.4])
AIR_CD = 0.049                               # air drag / (dynamic pressure x volume^(2/3)), TN 716 figure 19, near level


def beam_for(m=M, reserve=RESERVE) -> float:
    return ((1 + reserve) * m / 2 / WATER / VOLUME) ** (1 / 3)


BEAM = 0.65                                  # m. The rule asks for beam_for() = 0.639
FLOAT_L = 1000 * VOLUME * BEAM**3
# where the floats sit
CG_X = 2.24
STEP_X = CG_X + CG_AHEAD * BEAM
BOW_X, STERN_X = STEP_X - FORE * BEAM, STEP_X + AFT * BEAM
GAP = 2.10                                   # between the middles of the floats
DRAFT = 0.62 * BEAM                          # at full weight, TN 716 figure 17
SET = 3.0                                    # degrees: the body points this much higher than the floats
TIP_CLEAR = 0.55                             # m, propeller tip above calm water. The old US rule asked for 0.46 (18 inches); more keeps spray off the blades
REST = 3.0                                   # degrees nose up of the floats at rest with the centre of mass where the tests had it


def heights() -> dict:
    """Level body. The water plane at rest is turned by SET + REST against it."""
    water_at_prop = b2.PROP_Z - b2.PROP_D / 2 - TIP_CLEAR
    water_at_step = water_at_prop - (STEP_X - b2.PROP_X) * math.tan(math.radians(-(SET + REST)))   # nose up: the water is higher further aft, seen from the body
    keel = water_at_step - DRAFT
    return dict(water_prop=water_at_prop, keel_step=keel, deck_step=keel + DEPTH * BEAM, belly=0.76, gap_deck_belly=0.76 - keel - DEPTH * BEAM)


# ---------------------------------------------------------------- floating at rest: slices of both floats against a tilted water plane
def section(x: float):
    """Half width, keel height and deck height at x beams from the bow; heights in beams above the keel at the step."""
    if x <= FORE:
        half = 0.5 * (1 - max(0.0, 1 - x / 1.9) ** 2.4)
        keel = 0.74 * max(0.0, 1 - x / 3.0) ** 2.6
    else:
        half = 0.5 - 0.28 * ((x - FORE) / AFT) ** 1.8
        keel = STEP + (x - FORE) * math.tan(math.radians(TAIL_UP))
    return max(0.02, half), keel, DEPTH


def outline(x: float) -> np.ndarray:
    h, k, d = section(x)
    chine = min(k + h * math.tan(math.radians(RISE)), d - 0.05)
    r = min(h, d - chine)
    arc = [(h * math.cos(a), d - r + r * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
    return np.array([(0, k), (h, chine)] + arc + [(-h, chine)])


def clip(p: np.ndarray, a: float, c: float):
    """Area and centroid of the part of a polygon below the line z = c + a y."""
    f = p[:, 1] - c - a * p[:, 0]
    out = []
    for i in range(len(p)):
        j = (i + 1) % len(p)
        if f[i] <= 0:
            out.append(p[i])
        if (f[i] < 0) != (f[j] < 0):
            u = f[i] / (f[i] - f[j])
            out.append(p[i] + u * (p[j] - p[i]))
    if len(out) < 3:
        return 0.0, 0.0, 0.0
    q = np.array(out)
    y, z = q.T
    y2, z2 = np.roll(y, -1), np.roll(z, -1)
    cr = y * z2 - y2 * z
    s = cr.sum() / 2
    return (abs(s), float(((y + y2) * cr).sum() / (6 * s)), float(((z + z2) * cr).sum() / (6 * s))) if abs(s) > 1e-9 else (0.0, 0.0, 0.0)


CUTS = 30
STATIONS = (np.arange(CUTS) + 0.5) * LENGTH / CUTS
OUTLINES = [outline(x) for x in STATIONS]
SCALE = VOLUME / sum(clip(o, 0, 9)[0] * LENGTH / CUTS for o in OUTLINES)   # the simple shape is brought to the tested volume
WALLS = (0.0, 1.35, 2.75, FORE, 5.15, 6.20, LENGTH)                       # watertight walls: six compartments in each float; the old rule asked for four
FOAM = {0: 0.6, 5: 0.6}                                     # closed foam fills this share of the first and last one, so holed they still float that much


def immersed(z: float, trim: float, heel: float, holes=()) -> tuple:
    """Water pushed aside (kg) and its centre (x aft from the step, y, z above the keel) in metres. z: water above the keel at the step."""
    m = mx = my = mz = 0.0
    a, tr = math.tan(math.radians(heel)), math.tan(math.radians(trim))
    for side in (-1, 1):
        y0 = side * GAP / 2 / BEAM
        for x, o in zip(STATIONS, OUTLINES):
            k = sum(w <= x for w in WALLS) - 1
            left = FOAM.get(k, 0.0) if (side, k) in holes else 1.0
            if not left:
                continue
            s, y, h = clip(o, a, z / BEAM + (x - FORE) * tr + a * y0)
            w = left * s * SCALE * LENGTH / CUTS * BEAM**3 * WATER
            m, mx, my, mz = m + w, mx + w * (x - FORE) * BEAM, my + w * (y + y0) * BEAM, mz + w * h * BEAM
    return (m, mx / m, my / m, mz / m) if m > 0 else (0.0, 0.0, 0.0, 0.0)


def cg_height() -> float:
    return 1.22 - heights()["keel_step"]       # centre of mass over the keel; 1.22 above the wheels' ground


def righting(m, cg_x, trim, heel, holes=()):
    """Water height for this weight, and the moments (N m) that turn the nose down (+) and heel back (+)."""
    a, b = 0.30, 0.45
    fa, fb = immersed(a, trim, heel, holes)[0] - m, immersed(b, trim, heel, holes)[0] - m
    for _ in range(12):
        if abs(fb) < 0.3 or abs(fb - fa) < 1e-6:
            break
        a, fa, b = b, fb, min(1.4, max(-0.6, b - fb * (b - a) / (fb - fa)))
        fb = immersed(b, trim, heel, holes)[0] - m
    z = b
    w, x, y, h = immersed(z, trim, heel, holes)
    zg, tr, he = cg_height(), math.radians(trim), math.radians(heel)
    return z, m * G * ((x - cg_x) * math.cos(tr) + (zg - h) * -math.sin(tr)), m * G * (y * math.cos(he) - (zg - h) * math.sin(he)), w


def rest(m, cg_x=-CG_AHEAD * BEAM, holes=()):
    """Trim and heel at which the aircraft floats, or None if it does not come to rest within 14 degrees."""
    trim = heel = 0.0
    for _ in range(60):
        z, mt, mh, w = righting(m, cg_x, trim, heel, holes)
        if abs(w - m) > 2:
            return None
        k1 = (righting(m, cg_x, trim + 0.5, heel, holes)[1] - mt) / 0.5
        k2 = (righting(m, cg_x, trim, heel + 0.5, holes)[2] - mh) / 0.5
        d1, d2 = -mt / k1 if abs(k1) > 1 else 0, -mh / k2 if abs(k2) > 1 else 0
        trim, heel = trim + max(-1.5, min(1.5, 0.8 * d1)), heel + max(-1.5, min(1.5, 0.8 * d2))
        if abs(trim) > 14 or abs(heel) > 14:
            return None
        if abs(d1) + abs(d2) < 0.02:
            break
    return dict(water=z, trim=trim, heel=heel)


def afloat() -> dict:
    out = dict(rest=rest(M))
    top = out["rest"]["trim"]
    out["roll_curve"] = {h: righting(M, -CG_AHEAD * BEAM, top, h)[2] for h in (2, 4, 6, 8, 10, 12, 15, 20)}
    k = out["roll_curve"][2] / math.radians(2) / (M * G)
    p = (righting(M, -CG_AHEAD * BEAM, top + 1, 0)[1] - righting(M, -CG_AHEAD * BEAM, top - 1, 0)[1]) / math.radians(2) / (M * G)
    out["gm_roll"], out["gm_pitch"] = k, p
    # side wind that heels it to 6 degrees: wing and body side, force 1.3 m above the water, and lift on the raised wing
    best = max(out["roll_curve"].values())
    v = 5.0
    side = lambda v, heel: 0.5 * 1.225 * v * v * (7.5 * 0.9 * 1.5 + b2.S * 0.10 * heel * math.radians(1) * 57.3 * 0.5 * 1.2)
    while side(v, 8) < 0.5 * best and v < 40:
        v += 0.25
    out["side_wind_half_kt"] = v / KT
    out["one_flooded"] = {k: rest(M, holes=((1, k),)) for k in range(6)}
    out["two_flooded"] = {(k, k + 1): rest(M, holes=((1, k), (1, k + 1))) for k in range(5)}
    return out


# ---------------------------------------------------------------- weight and balance
def drawn_gear() -> float:
    return b2.GROWTH * (b2.PARTS["gear"] + 6.0 + 3.0 + 6.5)          # legs, wheels, dampers, brakes, as in tough.py
TAIL_OFF = 7.9        # tail wheel leg with fork, wheel, damper and link; the hinge, winch and cables stay in
OFF = dict(wheels=(drawn_gear(), 1.62, 0.45), steps=(b2.GROWTH * 2.8, 2.36, 0.65),
           tail_wheel=(b2.GROWTH * TAIL_OFF, 6.27, 1.25))
# kg, x, z. Two floats of foam and glass, 900 L each. A bought composite pair of 1,010 L each weighs 120 kg with all fittings
ON = {"two floats with bows, lids and pump caps": (73.2, STEP_X - 0.35, 0.0), "legs, cross tubes, wires, deck fittings": (36.5, 2.1, 0.45), "water rudders and cables": (5.4, 3.9, 0.1),
      "attachment parts": (1.4, 3.15, 0.72), "fins under the tail and on the tailplane": (4.1, 6.54, 1.65)}
FLOAT_SET = sum(v[0] for v in ON.values())
EMPTY = t.BASE_EMPTY - sum(v[0] for v in OFF.values()) + FLOAT_SET


def balance() -> dict:
    from . import handling                                            # weights and places as drawn. Imported here because handling needs flutter.py, which needs this file
    wheels = [tuple(i[:3]) for i in handling.empty_items()]
    floats = wheels + [(-k, x, z) for k, x, z in OFF.values()] + list(ON.values())
    out = dict(empty_wheels=point(wheels), empty_floats=point(floats), loads={})
    full = b2.TANK_L * t.ENGINE.fuel_density
    for name, (crew, bags, fuel) in {"two people, full bags, fuel to 980 kg": (140, 40, None), "two people, no bags, full tanks": (140, 0, full), "tall pilot alone, little fuel": (90, 0, 12),
                                     "light pilot alone, little fuel": (50, 0, 12), "light pilot alone, full tanks": (50, 0, full), "two people, full bags, little fuel": (140, 40, 12)}.items():
        fuel = min(full, M - EMPTY - crew - bags) if fuel is None else fuel
        p = point(floats + b3.load_items(crew, bags, fuel))
        if bags >= LOCKER_KG:
            q = point(floats + b3.load_items(crew, bags - LOCKER_KG, fuel) + [(LOCKER_KG, LOCKER_X, 0.1)])
            out["loads"][name + ", 20 kg of it in the floats"] = q | dict(fuel_l=fuel / t.ENGINE.fuel_density, cg_pct=100 * (q["x"] - b2.WING_LE) / b2.CHORD)
        out["loads"][name] = p | dict(fuel_l=fuel / t.ENGINE.fuel_density, cg_pct=100 * (p["x"] - b2.WING_LE) / b2.CHORD)
    return out


LOCKER_KG, LOCKER_X = 20.0, 1.45              # bags in two lockers in the floats instead of behind the seats


def point(items) -> dict:
    m = sum(i[0] for i in items)
    return dict(m=m, x=sum(i[0] * i[1] for i in items) / m, z=sum(i[0] * i[2] for i in items) / m)


def stability() -> dict:
    pair = 2 * FLOAT_L / 1000
    loss = 100 * 2 * 0.90 * pair / (b2.S * b2.CHORD) / (0.9 * b3.lift_slope(b2.SPAN**2 / b2.S))
    from . import handling
    margins = {n: 100 * handling.neutral_point() - p["cg_pct"] - loss for n, p in balance()["loads"].items()}
    yaw = lambda **k: b3.yaw(handling.FIN_NEW, 6.75 - b3.CG_X, b3.body_volume(b3.SIDE_B3), b2.S, b2.SPAN, **k)
    fin = 0.0
    while yaw(floats=pair, belly_fin=fin) < 0.050:
        fin += 0.01
    return dict(pitch_loss=loss, margins=margins, yaw_wheels=yaw(), yaw_floats=yaw(floats=pair), fin=fin, drawn=fins_worth())


# fins as drawn: m2, x of the middle, height over depth that counts (each stands on a surface that closes one end)
FINS = {"under the tail": (0.148, 6.35, 0.85), "on the tailplane": (2 * 0.166, 6.62, 1.3)}


def fins_worth() -> float:
    """The drawn fins as if they were more area of the main fin, m2. Small, low fins do less for their size."""
    arm = 6.75 - b3.CG_X
    return sum(a * b3.lift_slope(ar) * (x - b3.CG_X) for a, x, ar in FINS.values()) / (b3.lift_slope(1.55) * arm)


# ---------------------------------------------------------------- in the air
FLOAT_DRAG_LOW = 2 * AIR_CD * (FLOAT_L / 1000) ** (2 / 3) + 0.045 + 0.020   # tunnel value of two floats, 12 m of teardrop tube with cross bars and wires, joints
FLOAT_DRAG, FLOAT_DRAG_HIGH = 0.28, 0.40     # m2. Real floatplanes lose more speed than such sums say, so the plan is nearly twice as much. Own estimate, no measured value found
WATER_FACTOR = 1.15                          # on the water drag of the charts, so that the two NASA examples come out near their distances. See nasa_check()


def aircraft(extra_f=0.0, m=M):
    return replace(t.BASE, name="Portage B3-S", mtow=m, f0=t.BASE.f0 - b2.ARCH.extra_f + FLOAT_DRAG + extra_f, h_thrust=0.35)


# ---------------------------------------------------------------- on the water
def plane(x: float, trim: float) -> float:
    a, b = np.interp(x, PLANE_X, PLANE_6), np.interp(x, PLANE_X, PLANE_8)
    return float(a + (b - a) * (trim - 6) / 2)


def water_drag(load: float, v: float, beam: float, trim=7.0, old=WATER) -> float:
    """N for both floats, their air drag included. load: N on the water in all."""
    if load <= 0 or v <= 0.05:
        return 0.0
    c = load / 2 / (old * G * beam**3)
    cv = v / math.sqrt(G * beam)
    hump = 1 / (5.1 - 0.78 * (min(c, 2.2) - 0.9))                    # TN 716: 5.1 at a load coefficient of 0.9, 4.4 at 1.8
    if cv <= 3.5:
        rise = np.interp(cv, [0, 0.8, 1.4, 2.0, 2.6, 3.1, 3.5], [0, 0.04, 0.22, 0.72, 0.97, 1.0, 1.0])     # shape of the curve in TN 1524, figure 3
        return load * hump * rise
    fast = 1 / max(0.02, plane(math.sqrt(c) / cv, trim))
    y = min(1.0, (cv - 3.5) / 1.3)
    return load * ((1 - y) * hump + y * fast)


def run(m=M, h=0.0, hot=0.0, wind=0.0, ac=None, beam=BEAM, worse=WATER_FACTOR, trim=7.0) -> dict:
    """Take-off from calm water. worse: factor on the water drag."""
    ac = ac or aircraft()
    air = replace(ac, f0=ac.f0 - 2 * AIR_CD * (VOLUME * beam**3) ** (2 / 3))        # the charts already hold the air drag of the floats
    rho = isa_density(h, hot)
    p = ac.engine.p_to * 1000 * ac.engine.power_factor(rho)
    v_off = 1.10 * stall_speed(ac, ac.cl_to, m, rho)
    cl_off = 2 * m * G / (rho * ac.s * v_off**2)
    v, s, clock, dt, least = max(wind, 0.0), 0.0, 0.0, 0.05, (9.9, 0.0)
    while v < v_off:
        q = 0.5 * rho * v * v
        cl = 1.35 if v < 0.85 * v_off else 1.35 + (cl_off - 1.35) * (v / v_off - 0.85) / 0.15
        d = q * (air.f0 + ac.dcd_to * ac.s) + 0.85 * q * ac.s * cl**2 / (math.pi * ac.ar * ac.e)
        r = worse * water_drag(m * G - q * ac.s * cl, v - wind, beam, trim)
        tr = thrust(p, v, rho, ac.prop)
        if v - wind > 3:
            least = min(least, ((tr - d - r) / (m * G), v - wind))
        a = (tr - d - r) / m
        if a < 0.05:
            return dict(run=math.inf, over=math.inf, time=math.inf, v_off=v_off, least=least)
        v, s, clock = v + a * dt, s + (v - wind) * dt, clock + dt
    v2 = 1.10 * v_off
    gamma = math.asin(min(0.5, max(1e-3, (thrust(p, v2, rho, ac.prop) - drag(ac, v2, rho, m, ac.dcd_to * ac.s, 6.0)) / (m * G))))
    return dict(run=s, over=s + 0.5 * v2 * v2 / (0.18 * G) * gamma + 15.24 / math.tan(gamma) * (1 - wind / v2), time=clock, v_off=v_off, least=least)


def stop(m=M, ac=None) -> dict:
    """Landing on calm water: from touch-down to walking speed, and from 15 m height."""
    ac = ac or aircraft()
    v = 1.10 * stall_speed(ac, ac.cl_ld, m)
    v_app, x, touch = 1.25 * stall_speed(ac, ac.cl_ld, m), 0.0, v
    while v > 2.5:
        q = 0.5 * 1.225 * v * v
        x += v * 0.05
        v -= 0.05 * (water_drag(max(0.0, m * G - q * ac.s * 0.9), v, BEAM, 5.0) + q * (ac.f0 + ac.dcd_ld * ac.s)) / m
    return dict(run=x, over=x + 15.24 / math.tan(math.radians(4.5)) + (v_app**2 - touch**2) / (0.24 * G), touch=touch)


def nasa_check(worse=WATER_FACTOR) -> dict:
    """Repeats the two examples of TN 1524 with this method: distances of 1,670 and 2,740 feet, total drag of about 250 and 520 lb at the hump."""
    out = {}
    lb, ft = 4.448, 0.3048
    for name, w, b, cd0, inc, t0, slope, dist in (("A", 1250, 1.755, 0.060, 5.0, 430, 1.85, 1670), ("B", 2500, 2.215, 0.020, 4.0, 990, 3.15, 2740)):
        beam, s, v, clock, x = b * ft, 167 * ft * ft, 0.0, 0.0, 0.0
        cl = lambda trim: 0.065 + 0.0785 * (trim + inc)
        off = math.sqrt(2 * w * lb / (1.225 * s * cl(6)))
        peak = 0.0
        while v < off * 0.999 and clock < 90:
            cv = v / math.sqrt(G * beam)
            trim = np.interp(cv, [0, 2, 3.6, 4.6], [3, 8, 11.5, 6])
            c = cl(trim)
            q = 0.5 * 1.225 * v * v * s
            r = worse * water_drag(w * lb - q * c, v, beam, 6.0, 1025) + q * (cd0 + 0.008 + c * c / (math.pi * 8))
            if cv < 3.6:
                peak = max(peak, r)
            a = max(0.02, ((t0 - slope * v / ft) * lb - r) / (w * lb / G))
            v, x, clock = v + a * 0.05, x + v * 0.05, clock + 0.05
        out[name] = dict(run_ft=x / ft, nasa_ft=dist, hump_lb=peak / lb, time=clock)
    return out


# ---------------------------------------------------------------- loads on the frame of the floats
def step_factor(m=M) -> float:
    """Landing load factor at the step, old US rule 23.527, with the rule's lowest value of 2.33."""
    return max(2.33, 0.012 * (stall_speed(t.BASE, t.BASE.cl_ld, m) / KT) ** 2 / (math.tan(math.radians(RISE)) ** (2 / 3) * (m / 0.4536) ** (1 / 3)))


# where the frame of the floats meets the body: four points, two in front and two behind the doors
FRONT, REAR = (1.150, 0.420, 0.720), (3.150, 0.330, 0.720)
FEET = (0.70, 1.85, 3.35)                    # x of the three feet on each float
BODY_SHARE = 1 - 107 / M                     # the floats carry their own weight, so the body fittings get this share of the push
ALU = dict(e=69e9, g=26e9, rho=2700.0, strong=240e6)      # 6061-T6 tube, yield
LEGS_Z, TIE_Z = dict(F=0.613, R=0.664), dict(F=0.612, R=0.663)      # heights at which the legs and the cross tubes meet
PLATES = dict(a=9.6e-4, i=2.9e-7, j=4e-7, d=0.060, kg=7.5)          # steel joint pieces; stiffness counted as aluminum, so a third of the real one
TUBES = dict(strut=(0.0572, 0.0032), bar=(0.0635, 0.0032), tie=(0.0508, 0.0032))        # diameter, wall: struts, cross bars between the floats
WIRE = dict(d=0.0056, strong=1100e6)         # stainless wires crossing between the legs


def tube(d, w) -> dict:
    a, i = math.pi / 4 * (d**2 - (d - 2 * w) ** 2), math.pi / 64 * (d**4 - (d - 2 * w) ** 4)
    return dict(a=a, i=i, j=2 * i, d=d, kg=a * ALU["rho"])


def beam_matrix(p, q, e, g, a, i, j, pinned=False):
    d = np.subtract(q, p)
    l = float(np.linalg.norm(d))
    ex = d / l
    up = np.array([0, 0, 1.0]) if abs(ex[2]) < 0.9 else np.array([1.0, 0, 0])
    ey = np.cross(up, ex); ey /= np.linalg.norm(ey)
    rot = np.array([ex, ey, np.cross(ex, ey)])
    k = np.zeros((12, 12))
    k[0, 0] = k[6, 6] = e * a / l; k[0, 6] = k[6, 0] = -e * a / l
    if not pinned:
        k[3, 3] = k[9, 9] = g * j / l; k[3, 9] = k[9, 3] = -g * j / l
        for u, v, s_ in ((1, 5, 1), (2, 4, -1)):
            for (r, c, val) in ((u, u, 12 / l**3), (u, v, s_ * 6 / l**2), (u, u + 6, -12 / l**3), (u, v + 6, s_ * 6 / l**2), (v, v, 4 / l), (v, u + 6, -s_ * 6 / l**2), (v, v + 6, 2 / l), (u + 6, u + 6, 12 / l**3), (u + 6, v + 6, -s_ * 6 / l**2), (v + 6, v + 6, 4 / l)):
                k[r, c] = k[c, r] = e * i * val
    big = np.zeros((12, 12))
    for n in range(4):
        big[3 * n:3 * n + 3, 3 * n:3 * n + 3] = rot
    return k, big, l


def frame(tubes=TUBES) -> dict:
    """Small frame calculation: forces in the tubes and at the four body fittings for five landings. Load factors include our own 1.3 on top of the old rule."""
    h = heights()
    deck = lambda x: h["deck_step"] + (x - STEP_X) * math.tan(math.radians(SET))
    nodes, index = [], {}
    def node(name, p):
        index[name] = len(nodes); nodes.append(np.array(p, float))
    for s in (-1, 1):
        for q, at in (("F", FRONT), ("R", REAR)):
            node((q, s), (at[0], s * at[1], at[2])); node((q + " legs", s), (at[0], s * at[1], LEGS_Z[q])); node((q + " tie", s), (at[0], s * at[1], TIE_Z[q]))
        for n, x in zip("ABC", FEET):
            node((n, s), (x, s * GAP / 2, deck(x)))
        node(("bow", s), (BOW_X + 0.9, s * GAP / 2, deck(BOW_X + 0.9))); node(("step", s), (STEP_X, s * GAP / 2, deck(STEP_X))); node(("stern", s), (STERN_X - 0.5, s * GAP / 2, deck(STERN_X - 0.5)))
    parts = []
    st, ba, ti = (tube(*tubes[k]) for k in ("strut", "bar", "tie"))
    for s in (-1, 1):
        for a, b in (("F", "A"), ("F", "B"), ("R", "B"), ("R", "C")):
            parts.append(("strut", (a + " legs", s), (b, s), st, False))
        for q in "FR":
            parts += [("plates", (q, s), (q + " legs", s), PLATES, False), ("plates", (q + " legs", s), (q + " tie", s), PLATES, False)]
        order = sorted([("bow", BOW_X + 0.9), ("A", FEET[0]), ("B", FEET[1]), ("step", STEP_X), ("C", FEET[2]), ("stern", STERN_X - 0.5)], key=lambda q: q[1])
        for (a, _), (b, _) in zip(order, order[1:]):
            parts.append(("float", (a, s), (b, s), dict(a=8e-3, i=6e-5, j=1e-4, d=0.5, kg=0), False))      # the float itself, a stiff box
    parts += [("bar", ("A", -1), ("A", 1), ba, False), ("bar", ("C", -1), ("C", 1), ba, False), ("tie", ("F tie", -1), ("F tie", 1), ti, False), ("tie", ("R tie", -1), ("R tie", 1), ti, False)]
    wire = dict(a=math.pi / 4 * WIRE["d"] ** 2 * 190 / 69 * 0.7, i=1e-12, j=1e-12, d=WIRE["d"], kg=math.pi / 4 * WIRE["d"] ** 2 * 7900)
    for a, b in (("F", "A"), ("R", "C")):
        for s in (-1, 1):
            parts.append(("wire", (a + " tie", s), (b, -s), wire, True))
    n = len(nodes)
    big = np.zeros((6 * n, 6 * n)); store = []
    for kind, a, b, sec, pin in parts:
        ia, ib = index[a], index[b]
        k, rot, l = beam_matrix(nodes[ia], nodes[ib], ALU["e"], ALU["g"], sec["a"], sec["i"], sec["j"], pin)
        dof = list(range(6 * ia, 6 * ia + 6)) + list(range(6 * ib, 6 * ib + 6))
        big[np.ix_(dof, dof)] += rot.T @ k @ rot
        store.append((kind, a, b, sec, k, rot, l, dof))
    # held up and down and lengthwise at all four points, sideways on one side only (assumption for this sum)
    fixed = [6 * index[(q, s)] + i for q in "FR" for s in (-1, 1) for i in (0, 2)] + [6 * index[(q, 1)] + 1 for q in "FR"]
    free = [i for i in range(6 * n) if i not in fixed]
    w, n0, keel = M * G, 1.3 * step_factor(), -DEPTH * BEAM
    def push(f, where, s, up, aft=0.0, side=0.0):
        i = 6 * index[(where, s)]
        f[i:i + 3] += (aft, side, up)
        f[i + 3] += -keel * side; f[i + 4] += keel * aft                                # the water pushes on the keel, below the deck
    cases = {}
    f = np.zeros(6 * n); [push(f, "step", s, n0 * w / 2, 0.25 * n0 * w / 2) for s in (-1, 1)]; cases["hard landing on both steps"] = f
    f = np.zeros(6 * n); [push(f, "bow", s, 0.5 * n0 * w / 2, 0.25 * n0 * w / 2) for s in (-1, 1)]; cases["bows into a wave"] = f
    f = np.zeros(6 * n); [push(f, "stern", s, 0.5 * n0 * w / 2) for s in (-1, 1)]; cases["sterns first"] = f
    f = np.zeros(6 * n); push(f, "step", 1, 0.75 * n0 * w / 2, 0.15 * n0 * w / 2, -0.25 * math.tan(math.radians(RISE)) * n0 * w / 2 * 2); cases["one float first, sliding sideways"] = f                 # twice the side force of the old rule
    f = np.zeros(6 * n); push(f, "bow", 1, 0.5 * n0 * w / 2, 0.25 * n0 * w / 2); cases["one bow into a wave"] = f
    out = dict(cases={}, n=n0)
    worst = {}
    for name, f in cases.items():
        u = np.zeros(6 * n)
        u[free] = np.linalg.solve(big[np.ix_(free, free)], f[free])
        reach = big @ u - f
        fit = {q: max(float(np.linalg.norm(reach[6 * index[(q, s)]:6 * index[(q, s)] + 3])) for s in (-1, 1)) * BODY_SHARE / 1000 for q in "FR"}
        up = {q: [float(-reach[6 * index[(q, s)] + 2]) / 1000 for s in (-1, 1)] for q in "FR"}
        for kind, a, b, sec, k, rot, l, dof in store:
            if kind == "float":
                continue
            e = k @ rot @ u[dof]
            axial = float(e[6])                                                          # pull positive
            bend = max(math.hypot(e[4], e[5]), math.hypot(e[10], e[11]))
            if kind == "wire":
                used = 1.5 * max(0.0, axial) / (math.pi / 4 * WIRE["d"] ** 2 * WIRE["strong"])
            else:
                stress = 1.5 * (abs(axial) / sec["a"] + bend * sec["d"] / 2 / sec["i"]) / ALU["strong"]
                euler = math.pi**2 * ALU["e"] * sec["i"] / l**2
                used = max(stress, 1.5 * max(0.0, -axial) / euler + 1.5 * bend * sec["d"] / 2 / sec["i"] / ALU["strong"])
            if used > worst.get(kind, (0,))[0]:
                worst[kind] = (used, name, axial / 1000, bend)
        push_kn = {q + "lr"[s > 0]: [float(-v) * BODY_SHARE / 1000 for v in reach[6 * index[(q, s)]:6 * index[(q, s)] + 3]] for q in "FR" for s in (-1, 1)}
        out["cases"][name] = dict(front_kn=fit["F"], rear_kn=fit["R"], up=up, push_kn=push_kn)     # push_kn: aft, right, up on the body
    out["worst"] = {k: dict(used=v[0], case=v[1], axial_kn=v[2], bend_nm=v[3]) for k, v in worst.items()}
    out["kg"] = sum(sec["kg"] * l for kind, _, _, sec, _, _, l, _ in store if kind != "float")
    pin = math.pi / 4 * 0.016**2 * 2 * 0.6 * 860e6 / 1000                                # 16 mm bolt, held on both sides
    out["bolt_used"] = 1.5 * max(max(c["front_kn"], c["rear_kn"]) for c in out["cases"].values()) / pin
    return out


def study() -> dict:
    ac = aircraft()
    drags = dict(tunnel=FLOAT_DRAG_LOW, plan=FLOAT_DRAG, high=FLOAT_DRAG_HIGH)
    air = {}
    for n, f in drags.items():
        a = aircraft(f - FLOAT_DRAG)
        air[n] = dict(f=f, fast_kt=speed_at_power(a, 0.75 * a.engine.p_mc, 2440, 0.95 * M) / KT, climb=climb_rate(a, 0, M), nm=plus.range_nm(a, EMPTY, b2.TANK_L, 180)[1])
    w = t.BASE
    air["wheels"] = dict(fast_kt=speed_at_power(w, 0.75 * w.engine.p_mc, 2440, 0.95 * M) / KT, climb=climb_rate(w, 0, M), nm=plus.range_nm(w, t.BASE_EMPTY, b2.TANK_L, 180)[1])
    runs = {"full weight, sea level": run(), "full weight, sea level, a third more water drag": run(worse=1.33 * WATER_FACTOR), "full weight, sea level, 10 kt wind": run(wind=10 * KT), "800 kg, sea level": run(800),
            "full weight, lake at 1,500 m": run(h=1500), "full weight, lake at 1,500 m, 20 C warmer": run(h=1500, hot=20), "800 kg, lake at 1,500 m, 20 C warmer": run(800, h=1500, hot=20)}
    return dict(float=dict(beam=BEAM, rule_beam=beam_for(), litres=FLOAT_L, length=LENGTH * BEAM, height=DEPTH * BEAM, reserve=100 * (2 * FLOAT_L / M - 1), bow=BOW_X, step=STEP_X, stern=STERN_X, gap=GAP, **heights()),
                empty=EMPTY, useful=M - EMPTY, on={k: v[0] for k, v in ON.items()}, off={k: v[0] for k, v in OFF.items()}, balance=balance(), stability=stability(), afloat=afloat(), air=air, runs=runs, stop=stop(), nasa=nasa_check(), frame=frame())
