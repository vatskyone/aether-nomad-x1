"""The stronger version: wing spars, suspension, gusts, side wind and the way to 1,000 nm. Hand formulas for a first sizing, to be redone by an engineer.

Axes as in land.py. Each spar is a wooden I-beam held by a pin at the body and by its strut, free at the tip. The strut's inward push is included.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from . import b3, b3plus as plus, land as b2
from .core import G, KT, RHO0, climb_rate, takeoff
from .uncertainty import run as spread

FACTOR = 1.5
E_WOOD, WOOD_BEND, WOOD_PUSH = 9.0e9, 45e6, 34.5e6      # spruce: textbook 65 MPa in bending, cut to 45 for an I-beam; 34.5 MPa in compression along the grain
WOOD_RHO, SPLICE = 450.0, 1.15                          # kg/m3; glue, end blocks and doublers
# strips glued on top and bottom of a spar: stiffness Pa, stress allowed at break Pa, kg/m3 with glue
STRIP = {"wood": (9.0e9, 45e6, 480.0), "aluminium": (69e9, 260e6, 2800.0), "carbon": (125e9, 700e6, 1700.0)}
WING_KG, ROOT_PIN, HALF = 130.0, 0.605, b2.SPAN / 2
CM = -0.09                                              # nose-down moment of a cambered wing section, textbook value
FRONT_X, REAR_X = 0.25, 0.67                            # spars, fractions of the chord


def shares(v_kt: float, n: float, m: float) -> tuple:
    """Part of the lift carried by the front and rear spar: the lift moves back at high speed."""
    cl = n * m * G / (0.5 * RHO0 * (v_kt * KT) ** 2 * b2.S)
    front = (REAR_X - (0.25 - CM / cl)) / (REAR_X - FRONT_X)
    return front, 1 - front


def section(h, width, web, cap, strip=0.0, kind="wood") -> dict:
    """Spar with a strip on top and bottom: stiffness as if all wood, and weight per metre."""
    e, _, rho = STRIP[kind]
    r = e / E_WOOD
    a = width * h - (width - web) * (h - 2 * cap)
    i = (width * h**3 - (width - web) * (h - 2 * cap) ** 3) / 12
    return dict(h=h, i=i + 2 * r * width * strip * (h / 2 + strip / 2) ** 2, a=a + 2 * r * width * strip, kg_m=a * WOOD_RHO * SPLICE + 2 * width * strip * rho, r=r, strip=strip, kind=kind)


def use(sec, moment, push) -> float:
    """1.0 means it breaks at the planned breaking load."""
    wood = abs(moment) * (sec["h"] / 2) / sec["i"] / WOOD_BEND + push / sec["a"] / WOOD_PUSH
    if not sec["strip"]:
        return wood
    strip = (abs(moment) * (sec["h"] / 2 + sec["strip"]) / sec["i"] + push / sec["a"]) * sec["r"] / STRIP[sec["kind"]][1]
    return max(wood, strip)


def spar(m, n, share, inner, outer=None, strut_y=b2.STRUT_Y, fuel=0.0, tip=None) -> dict:
    """Moments at the breaking load. inner and outer: sections on each side of strut + 0.6 m; tip: section at the tip, the spar tapers to it."""
    y = np.linspace(0, HALF, 1181)
    dy = y[1] - y[0]
    lift = 0.5 * (1 / HALF + 4 / (math.pi * HALF) * np.sqrt(np.maximum(0, 1 - (y / HALF) ** 2)))
    w = 0.5 * n * FACTOR * G * share * (m * lift - np.where(y > 0.58, WING_KG / (HALF - 0.58), 0) - np.where((y > 0.606) & (y < 2.11), fuel / 1.504, 0))
    k = y > ROOT_PIN
    up = float(np.sum(w[k] * (y[k] - ROOT_PIN)) * dy / (strut_y - ROOT_PIN))
    body_y = 0.58
    push = up * (strut_y - body_y) / b2.STRUT_DROP
    pull = up * math.hypot(b2.STRUT_DROP, strut_y - body_y) / b2.STRUT_DROP
    mom = lambda a: float(np.sum(w[y > a] * (y[y > a] - a)) * dy) - (up * (strut_y - a) if a < strut_y else 0.0)
    span_in = strut_y - ROOT_PIN
    euler = math.pi**2 * E_WOOD * inner["i"] / span_in**2
    mid = max(abs(mom(a)) for a in np.linspace(ROOT_PIN, strut_y - 0.5, 30)) / max(0.05, 1 - push / euler)
    out = [(a, mom(a)) for a in np.linspace(strut_y, HALF - 0.3, 25)]
    def at(a):
        if a < strut_y + 0.6 or tip is None:
            return inner
        f = (a - strut_y - 0.6) / (HALF - strut_y - 0.6)
        return {**inner, **{q: (1 - f) * inner[q] + f * tip[q] for q in ("i", "a", "strip")}}
    return dict(moment=mom(strut_y), push_kn=push / 1000, pull_kn=pull / 1000, at_strut=use(inner, mom(strut_y), push), between=use(inner, mid, push),
                outside=max(use(at(a), q, 0) for a, q in out if a > strut_y + 0.05))


# ---------------------------------------------------------------- suspension
G_BODY = 0.61          # damper movement for each metre the wheel moves, from the drawing of B3 Plus
UNSPRUNG = 24.0        # kg, wheel, tyre, brake and the moving part of the arm


def drop(sink, mass, up, down, spring, preload, damp, blow, stop_len, stop_k, tyre_k=150e3, lift=2 / 3, dt=2e-5) -> dict:
    """One main wheel meets the ground. Two masses, tyre as a spring, spring and damper at the wheel, rubber and oil stop over the last stop_len metres.

    up, down: wheel travel above and below the parked position, m. The damper force grows with speed up to `blow` N, then a valve opens.
    """
    total = up + down
    zb, zw, vb, vw = 0.0, 0.0, -sink, -sink                # body and wheel, down is negative, tyre just touching, leg fully out
    peak = tyre = hit = 0.0
    m = mass / 2
    for _ in range(int(0.6 / dt)):
        s, vs = zw - zb, vw - vb                           # suspension closed by s
        f = preload + spring * s if s >= 0 else 1e6 * s + preload
        f += min(blow, damp * vs) if vs > 0 else max(-0.8 * blow, 1.6 * damp * vs)
        z = s - (total - stop_len)
        if z > 0 and stop_len:
            f += stop_k * z * (1.0 if vs > 0 else 0.4)     # the stop gives back little
        if s > total:
            f += 4e6 * (s - total)                         # metal on metal
            hit = max(hit, s - total)
        t = max(0.0, -zw * tyre_k)
        vb += (f / m - G * (1 - lift)) * dt
        vw += ((t - f) / UNSPRUNG - G) * dt
        zb += vb * dt
        zw += vw * dt
        peak, tyre = max(peak, f / (m * G)), max(tyre, t / (m * G))
        if vb > 0 and s < 0.5 * total:
            break
    return dict(peak=peak, tyre=tyre, bottoms=hit > 0, body_g=peak + lift)


# ---------------------------------------------------------------- the choice
LIMIT_G, STRUT_Y = 4.4, 3.345                           # strut meets the wing 60 cm further out, as drawn
FRONT, REAR = dict(h=0.205, width=0.036, web=0.012, cap=0.034), dict(h=0.125, width=0.028, web=0.010, cap=0.026)
REAR_NEW = {**REAR, "cap": 0.030}                     # upper and lower edge 4 mm thicker, as drawn, so that the wood alone still holds LIMIT_G if a strip comes loose
TIP = (0.018, 0.015)                                    # cap height at the tip, front and rear, as drawn
SHARE = (0.90, 0.35)                                    # worst case of each spar over the speed range, rounded up
STRIPS = {"wood": (0.021, 0.021), "aluminium": (0.0043, 0.0041), "carbon": (0.0015, 0.0015)}   # thickness that brings both spars below 0.9
STRIP_L = 4.2                                           # m of each spar half that gets strips, from the body outwards
GEAR_NOW = dict(up=0.18, down=0.0, spring=35e3, preload=940 / 2 * G, damp=3e3, blow=8e3, stop_len=0.05, stop_k=60e3)
GEAR_FIRST = dict(up=0.18, down=0.11, spring=25e3, preload=940 / 2 * G - 25e3 * 0.11, damp=5e3, blow=12e3, stop_len=0.07, stop_k=150e3)          # drawn until D-124
GEAR_NEW = dict(up=0.20, down=0.15, spring=22e3, preload=940 / 2 * G - 22e3 * 0.15, damp=5e3, blow=19e3, stop_len=0.09, stop_k=150e3)              # since D-125
SINK, HARD_SINK = 3.7, 5.5                                    # m/s: landing with 1.5 to breaking, and without a lasting bend. Before D-125: 3.2 and 4.5
# The same wheel arm hangs lower, so the propeller stays further from the ground: clearance.py
ARM_HINGE, ARM_HUB, ARM_EYE = (1.150, 0.720), (1.680, 0.370), (1.468, 0.585)         # the arm as its own drawing shows it, x and z
DROP = 0.08                                                    # m the wheel stands lower than in that drawing
GROUND = -DROP


def arm_turn(rise=0.0) -> float:
    """Radians the arm hangs lower than on its drawing, with the wheel `rise` metres above its parked place."""
    r = math.dist(ARM_HINGE, ARM_HUB)
    return math.asin((ARM_HINGE[1] - ARM_HUB[1] + DROP - rise) / r) - math.asin((ARM_HINGE[1] - ARM_HUB[1]) / r)


def on_arm(p, rise=0.0) -> tuple:
    """Where a point (x, z) of the drawing of the arm stands on the aircraft."""
    a = -arm_turn(rise)
    x, z = p[0] - ARM_HINGE[0], p[1] - ARM_HINGE[1]
    return ARM_HINGE[0] + x * math.cos(a) - z * math.sin(a), ARM_HINGE[1] + x * math.sin(a) + z * math.cos(a)


MAIN_X = on_arm(ARM_HUB)[0]                                    # parked main wheels
STRONG_MASS = 940.0                                     # kg, the mass all strength numbers are made for, together with LIMIT_G
FULL = 990.0                                            # kg, full weight of B3 since the longer legs (D-125), 980 before: the same forces, so the limit is FULL_G
FULL_G = LIMIT_G * STRONG_MASS / FULL
LONG_MASS = 1045.0                                      # kg, take-off only, for B3 Plus with full wing tanks


def spars() -> dict:
    now = [spar(940, 3.8, s, section(**g), tip=section(**{**g, "cap": t})) for g, s, t in zip((FRONT, REAR), SHARE, TIP)]
    moved = [spar(940, LIMIT_G, s, section(**g), strut_y=STRUT_Y, tip=section(**{**g, "cap": t})) for g, s, t in zip((FRONT, REAR_NEW), SHARE, TIP)]
    rows = []
    for kind, ts in STRIPS.items():
        two = [spar(940, LIMIT_G, s, section(**g, strip=t, kind=kind), strut_y=STRUT_Y, tip=section(**{**g, "cap": c})) for g, s, t, c in zip((FRONT, REAR_NEW), SHARE, ts, TIP)]
        kg = sum(4 * g["width"] * t * STRIP[kind][2] * STRIP_L for g, t in zip((FRONT, REAR_NEW), ts))
        rows.append(dict(kind=kind, mm=[1000 * t for t in ts], kg=kg, front=two[0], rear=two[1], worst=max(x[k] for x in two for k in ("at_strut", "between", "outside"))))
    # a round aluminium tube as the whole front spar: as thick as the wing allows
    d, wall = 0.200, 0.0025
    tube_kg = 2 * math.pi * d * wall * 2700 * 5.4
    tube = moved[0]["moment"] / (math.pi / 4 * d**2 * wall) / 260e6
    alone = min(LIMIT_G * FACTOR / max(x["at_strut"], x["between"], x["outside"]) for x in moved)
    holds = 3.8 * FACTOR / max(x["at_strut"] for x in now)
    return dict(wood_alone_g=alone, drawn_breaks_g=holds, now=now, moved=moved, rows=rows, tube=dict(kg=tube_kg, use=tube), wood_kg=2 * 5.4 * (section(**FRONT)["kg_m"]))


def long_g() -> float:
    """G limit at LONG_MASS with full wing tanks that loads the spar no more than LIMIT_G at 940 kg with empty ones."""
    s = section(**FRONT, strip=STRIPS["carbon"][0], kind="carbon")
    aim = max(spar(940, LIMIT_G, SHARE[0], s, strut_y=STRUT_Y)[k] for k in ("at_strut", "between"))
    n = LIMIT_G
    while max(spar(LONG_MASS, n, SHARE[0], s, strut_y=STRUT_Y, fuel=TANK_KG)[k] for k in ("at_strut", "between")) > aim:
        n -= 0.01
    return n


TANK_KG = plus.TANK_L * plus.ENGINE.fuel_density


def gust(v_kt, u, m) -> float:
    """G in a sudden gust of u m/s, old Part 23 formula."""
    ar = b2.SPAN**2 / b2.S
    a_w = 2 * math.pi * ar / (2 + math.sqrt(4 + ar**2))
    mu = 2 * (m / b2.S) / (RHO0 * b2.CHORD * a_w)
    return 1 + 0.88 * mu / (5.3 + mu) * RHO0 * u * v_kt * KT * a_w * b2.S / (2 * m * G)


def rough_speed(u, m, n) -> float:
    return (n - 1) / (gust(100, u, m) - 1) * 100


def strut(strut_y, n_down, jury: bool, d=0.044, wall=0.001) -> float:
    """Push in the front strut when the wing is loaded downward, against its buckling load. Above 1.0 it bends."""
    pull = spar(940, n_down, SHARE[0], section(**FRONT), strut_y=strut_y)["pull_kn"]
    length = math.hypot(b2.STRUT_DROP, strut_y - 0.58) / (2 if jury else 1)
    return 1000 * pull / (math.pi**2 * 205e9 * math.pi / 8 * d**3 * wall / length**2)


def side_wind(chord_part, degrees, v_kt=1.15 * 37) -> float:
    """Side wind (kt) that full rudder can hold straight at touch-down, without any crab. Thin-section rudder effect, cut by a quarter."""
    th = math.acos(2 * chord_part - 1)
    tau = 0.75 * (1 - (th - math.sin(th)) / math.pi)
    fin = 0.9 * b3.lift_slope(1.55) * b3.S_V * (6.75 - b3.CG_X) / (b2.S * b2.SPAN)
    return v_kt * math.sin(math.radians(tau * degrees * fin / b3.stability()["b3"]))


LIGHT_PROP = b3.PROPELLER_KG["light"] - b3.PROPELLER_KG["planned"]   # decision D-68
# kg, own estimates before drawing. Growth is added later
STRONG = [("Carbon strips on both spars with glass cloth under them, rear spar with thicker edges", 5.0), ("Struts 0.4 m longer, with small helper struts", 5.0), ("Longer dampers with an oil and rubber stop", 3.0),
          ("Stronger wheel arms, damper mounts and cage corners", 6.0), ("Larger rudder", 1.0)]
LIGHT = [("Carbon skins on body panels, floor and engine cover", -7.0), ("Aluminium tubes for the cross pieces inside the wing", -1.0),
         ("Automatic propeller with two blades instead of three, 22 kg", LIGHT_PROP)]
FUEL = [("Fuel injection without electronics, flown lean", 2.0)]
DRAWN = [("Belt bar, floor bars, small brackets and weld seams, found while drawing", 3.7), ("Joined wing centre, belly panel, large work light, longer exhaust", 5.6)]
CABIN = [("Interior: dashboard, lockers, folding seats, lining, heater, safety items, one stick instead of two", 13.8), ("Round balloon tyres", 6.5), ("Foot steps on both sides, removable", 2.8),
         ("Starlink Mini with holder and roof panel, removable", 1.9)]
# where these weights sit: kg as drawn, x and z in metres
CABIN_AT = [(3.4, 1.47, 1.45), (4.2, 2.95, 0.95), (2.5, 2.8, 0.95), (4.8, 1.9, 1.1), (7.0, 1.68, 0.37), (3.0, 2.36, 0.65), (2.1, 2.95, 2.07)]
# sized in light.py. Part of the calculated saving is kept back for bolt blocks and end fittings
LIGHTER = [("Wing beams with bought carbon rods at the edges and a birch plywood web", -12.3), ("Wing struts from aluminium tubes", -3.5), ("Door shells with carbon instead of glass fibre", -1.6),
           ("Teardrop tails of light foam behind the wing struts", 2.8)]
STRUT_DRAG = 0.019         # m2 on top of the 0.040 in sizing.py: 12 m of 50 and 44 mm tube and the helper struts, all with tails; own estimate, see light.py
LIGHTER_AT = [(-12.3, 2.35, 2.24), (-3.5, 2.15, 1.5), (-1.6, 2.35, 1.5), (2.8, 2.25, 1.5)]
FRAME_WELDED = 91.9        # kg, result of frame.py with weld metal and plates. Already in the lists, with growth: 47 kg planned, about 4 kg of the stronger corners above, and 2.3 kg of the belt bar, seat bars and frame seams in DRAWN
FRAME = [("Steel frame with calculated tube sizes instead of a first guess", round(FRAME_WELDED / b2.GROWTH - 47 - 4 - 2.3, 1))]
FRAME_AT = [(FRAME[0][1], 2.94, 1.31)]
TAIL = [("Tail wheel with spring, damper, lock and a wheel that can turn", 3.45), ("Firewall from titanium sheet instead of stainless steel", -1.0)]      # first: tailwheel.total_kg() less its OLD_KG
TAIL_AT = [(3.45, 6.25, 1.3), (-1.0, 1.10, 1.25)]
# calculated in joints.py, so growth is taken off again here
JOINTS = [(n, round(kg / b2.GROWTH, 2)) for n, kg in (("Wheel arms with calculated tubes, hardened after welding, and axles held by a bolt", -0.9), ("Steel ends of the wing struts, bushes, thicker bolts, thinner strut tubes", 0.5),
                                                      ("Engine mount with calculated tubes", 0.6), ("Vortex generators: small fins on top of the wing", 0.4))]
JOINTS_AT = [(kg, *at) for (_, kg), at in zip(JOINTS, ((1.7, 1.45, 0.52), (1.5, 2.15, 1.6), (1.0, 1.03, 1.3), (0.4, 1.9, 2.3)))]
# from the handling study, weighed on the drawing, so growth is taken off again here
HANDLING = [(n, round(kg / b2.GROWTH, 2)) for n, kg in (("Balance weights in the tips of ailerons, elevators and rudder", 5.55), ("Rudder built as light as the elevators", -2.25), ("Carbon rods and plate in thinner tailplane beams, bar under the fin", 0.2),
                                                        ("Battery behind the firewall instead of in the tail, with short cables", -1.7), ("Second way out: release shafts, windows on rip cords, belt cutter", 0.71),
                                                        ("Nose of the outer wing closed back to the front spar with carbon cloth", 1.3), ("Large cable wheels for the ailerons, also at the wing root", 1.5), ("Battery of 2.3 kg instead of 4 kg", -1.7), ("Stick and cross tube of thinner steel", -1.05))]
HANDLING_AT = [(HANDLING[0][1], 5.2, 2.2), (HANDLING[1][1], 7.05, 2.25), (HANDLING[2][1], 5.9, 1.7), (HANDLING[3][1], 2.75, 0.9), (HANDLING[4][1], 2.4, 1.8), (HANDLING[5][1], 1.95, 2.24), (HANDLING[6][1], 2.25, 1.4), (HANDLING[7][1], 1.2, 1.45), (HANDLING[8][1], 1.87, 1.0), (-4.54, 4.283, 1.09), (4.54, 1.2, 1.45)]      # the last two: the battery moves
# cooling, aileron tabs and locks, weighed on the drawing, so growth is taken off again here
LOCKS = [(n, round(kg / b2.GROWTH, 2)) for n, kg in (("Closed air box, cooling flap with cable, rubber seals", 0.38), ("Aileron tabs with rods, and more balance weight", 0.84), ("Two spring pins on each door", 1.08),
                                                     ("Locks and stops for the seat backs", 0.62), ("Pads for the fins of the float kit", 0.06), ("Dashboard board of 2.5 mm instead of 6 mm", -1.15), ("Door and side windows of 3 mm instead of 5 mm", -3.2))]
LOCKS_AT = [(kg, *at) for (_, kg), at in zip(LOCKS, ((0.95, 1.1), (2.9, 2.2), (2.37, 0.98), (2.46, 1.0), (6.65, 1.72), (1.48, 1.46), (2.65, 1.75)))]
# against shaking, see vibration.py, weighed on the drawing
CALM = [(n, round(kg / b2.GROWTH, 2)) for n, kg in (("Engine ring and larger slanted rubbers", 1.1), ("Ball joint, brace and rubber hanger for the exhaust", 0.35), ("Arm for the oil cooler, softer lip at the front", 0.14))]
CALM_AT = [(kg, *at) for (_, kg), at in zip(CALM, ((0.97, 1.32), (0.95, 0.90), (0.85, 1.42)))]
# bought parts with the weights their makers print, see bought.py
BOUGHT = [(n, round(kg / b2.GROWTH, 2)) for n, kg in (("Bought main wheels with disc and brake, 5.1 kg each, and the axle for them", -6.97), ("Rescue parachute of 21.7 kg for up to 1,050 kg", -4.53))]
BOUGHT_AT = [(kg, *at) for (_, kg), at in zip(BOUGHT, ((1.68, 0.37), (3.53, 1.12)))]
# longer legs, two sticks, throttle beside the seat and flap handle over the door (D-125 to D-128), so growth is taken off again here
NEXT = [(n, round(kg / b2.GROWTH, 2)) for n, kg in (("Wing struts, wheel arms and engine mount as weighed on the hollow drawing", 2.6), ("Wheel arms with thicker tubes", 0.9), ("Main dampers with 23 cm of stroke", 3.5),
                                                    ("Two sticks, joined under a cover in front of the seats", 2.4), ("Throttle, propeller and mixture levers beside the pilot seat", 0.5), ("Flap handle over the left door, rod and helper spring", 1.1))]
NEXT_AT = [(kg, *at) for (_, kg), at in zip(NEXT, ((1.6, 1.3), (1.45, 0.5), (1.45, 0.75), (1.87, 1.0), (1.8, 1.05), (2.4, 2.1)))]
# small fins on the wing: owners measured 1.2 to 13 % less stall speed, least with flaps down. Counted: 4 % more lift with flaps, which is 2 % less speed, and 1 % more drag. To be confirmed in the first flights
VG_LIFT, VG_DRAG = 1.04, 1.01
LEAN = 0.95            # fuel burned with injection and lean running, against without: own cautious estimate
TANKS = plus.STEPS[1][1]
CHANGE = sum(k for _, k in STRONG + LIGHT + FUEL + DRAWN + CABIN + LIGHTER + FRAME + TAIL + JOINTS + HANDLING + LOCKS + CALM + BOUGHT + NEXT)
PLUS_EMPTY = plus.EMPTY + b2.GROWTH * CHANGE
BASE_EMPTY = PLUS_EMPTY - b2.GROWTH * TANKS
ENGINE = replace(plus.ENGINE, bsfc=LEAN * plus.ENGINE.bsfc)
BASE = replace(plus.AIRCRAFT, name="Portage B3, stronger", mtow=FULL, engine=ENGINE, f0=VG_DRAG * (plus.AIRCRAFT.f0 + STRUT_DRAG),
               cl_clean=VG_LIFT * plus.AIRCRAFT.cl_clean, cl_to=VG_LIFT * plus.AIRCRAFT.cl_to, cl_ld=VG_LIFT * plus.AIRCRAFT.cl_ld)
PLUS = replace(BASE, name="Portage B3 Plus, long range", mtow=LONG_MASS)
CREWS = plus.LOADS


def flight(ac, empty, tank) -> dict:
    fields = dict(grass=takeoff(ac)["run"], hot=takeoff(ac, h=2000, d_temp=20)["run"], climb=climb_rate(ac, 0, ac.mtow), climb_hot=climb_rate(ac, 2000, ac.mtow, d_temp=20))
    return dict(empty=empty, mtow=ac.mtow, tank=tank, trips=[dict(name=n, l=plus.range_nm(ac, empty, tank, kg)[0], slow=plus.range_nm(ac, empty, tank, kg, 80)[1], nm=plus.range_nm(ac, empty, tank, kg)[1],
                                                                  fast=plus.range_nm(ac, empty, tank, kg, 105)[1]) for n, kg in CREWS], **fields)


def head_wind(ac, empty, tank, load, wind=15.0, kt=90.0) -> float:
    return plus.range_nm(ac, empty, tank, load, kt)[1] * (kt - wind) / kt


def study(pool) -> dict:
    kw = dict(payload=b2.REQ.payload, targets=b2.TARGETS, high=True, n=800)
    cases = [("B3, stronger", BASE, BASE_EMPTY, b2.TANK_L), ("B3 Plus, long range, at 990 kg", replace(PLUS, mtow=FULL), PLUS_EMPTY, plus.TANK_L), ("B3 Plus, long range, at 1,045 kg", PLUS, PLUS_EMPTY, plus.TANK_L)]
    jobs = [pool.submit(spread, aircraft=a, empty=e, mtow=a.mtow, tank_l=t, **(kw if i else kw | dict(n=4000))) for i, (_, a, e, t) in enumerate(cases)]          # more draws for the base model, whose goal is 95 of 100
    sinks = (3.2, 4.0, 4.5, 5.0)
    balance = {}
    for name, (crew, bags, fuel) in {"two people, full bags, full tanks": (140, 40, TANK_KG), "tall pilot alone, full tanks": (90, 0, TANK_KG), "light pilot alone, full tanks": (50, 0, TANK_KG), "light pilot alone, little fuel": (50, 0, 12)}.items():
        extra = [(b2.GROWTH * 10, 2.35, 2.0), (b2.GROWTH * 9, 1.45, 0.75), (b2.GROWTH, 6.95, 2.2), (-b2.GROWTH * 7, 2.6, 1.2), (-b2.GROWTH, 2.4, 2.2), (b2.GROWTH * 2, 0.75, 1.2)] + CABIN_AT + LIGHTER_AT + FRAME_AT + TAIL_AT + JOINTS_AT + HANDLING_AT + LOCKS_AT + NEXT_AT + CALM_AT + BOUGHT_AT
        items = b3.balance_items(b3.PROPELLER_KG["light"]) + [(b2.GROWTH * s[1], s[2], s[3]) for s in plus.STEPS] + extra + b3.load_items(crew, bags, fuel)
        balance[name] = b3.centre(items) | dict(mass=sum(i[0] for i in items))
    over = dict(base=flight(BASE, BASE_EMPTY + 20, b2.TANK_L), plus=flight(PLUS, PLUS_EMPTY + 20, plus.TANK_L))
    return dict(spars=spars(), long_g=long_g(), strut=dict(now=strut(b2.STRUT_Y, 1.5, False), long_bare=strut(STRUT_Y, 0.4 * LIMIT_G, False), long_jury=strut(STRUT_Y, 0.4 * LIMIT_G, True)),
                gear=dict(now=[drop(v, 940, **GEAR_NOW) for v in sinks], new=[drop(v, FULL, **GEAR_NEW) for v in sinks], new_no_stop=[drop(v, FULL, **{**GEAR_NEW, "stop_len": 0.0}) for v in sinks],
                          new_heavy=[drop(v, LONG_MASS, **GEAR_NEW) for v in sinks], damper_mm=1000 * G_BODY * (GEAR_NEW["up"] + GEAR_NEW["down"])),
                gust=dict(full_110=gust(110, 15.24, 940), light_110=gust(110, 15.24, 690), strong_full_90=gust(90, 20.1, 940), now=rough_speed(15.24, 940, 3.8), new=rough_speed(15.24, 940, LIMIT_G), new_strong=rough_speed(20.1, 940, LIMIT_G)),
                side=dict(now=side_wind(0.235, 24), new=side_wind(0.30, 28)), base=flight(BASE, BASE_EMPTY, b2.TANK_L), plus=flight(PLUS, PLUS_EMPTY, plus.TANK_L), over=over,
                plus_980=flight(replace(PLUS, mtow=FULL), PLUS_EMPTY, plus.TANK_L), before=flight(plus.AIRCRAFT, plus.EMPTY, plus.TANK_L), wind=head_wind(PLUS, PLUS_EMPTY, plus.TANK_L, 180),
                balance=balance, steps=STRONG + LIGHT + FUEL + DRAWN + CABIN + LIGHTER + FRAME + TAIL + JOINTS + HANDLING + LOCKS + CALM + BOUGHT + NEXT, cases=[dict(name=c[0], **j.result()) for c, j in zip(cases, jobs)])


def more_range() -> list:
    """Further steps for B3 Plus only: name, range with two people and full bags at 90 kt. One at a time."""
    a, e = PLUS, PLUS_EMPTY
    narrow = b2.ARCH.body_f * (1 - 1.00 / b2.CABIN_W)
    steps = [("Seats staggered by 30 cm, cabin 1.00 m wide", dict(f0=a.f0 - narrow), -3), ("Wing 1 m longer, same area", dict(b=a.b + 1.0), 8),
             ("Smaller wheels for paved strips", dict(f0=a.f0 - plus.SMALL_WHEELS, tyre=(0.50, 0.20)), -10)]
    r = lambda ac, kg, over=0: plus.range_nm(ac, e + b2.GROWTH * kg + over, plus.TANK_L, 180)[1]
    rows = [(n, r(replace(a, **k), kg), r(replace(a, **k), kg, 20)) for n, k, kg in steps]
    return rows
