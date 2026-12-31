"""How B3 flies and steers, from the aircraft as drawn: balance, stability, control power, side wind, rolling, control forces and spin recovery.
Hand formulas and textbook values, to be redone by an engineer and checked in careful test flights. Flutter is in flutter.py.

x aft, y right, z up, metres, body level.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from . import b3, flutter as fl, land as b2, tough as t
from .core import G, KT, RHO0, isa_density, stall_speed

# ---------------------------------------------------------------- weights of the drawn aircraft
DRAWN = (662.5, 2.240, 1.398)                    # kg, x, z: each part with its own weight at its own place in the 3D model, before the changes below
UNLISTED = (2.60, 1.30)                          # weld seams and small bolts: what is missing to the empty weight, about at the middle of the frame
CHANGES = [                                      # kg, x, y, z, what. Weighed on the drawing, so no growth
    (2.0, 2.56, 5.91, 2.23, "Aileron weights on arms at the wing tips"),
    (1.3, 1.95, 4.20, 2.24, "Nose of the outer wing closed back to the front spar"),
    (1.05, 2.25, 0.80, 1.40, "Large cable wheels under the floor and at the ailerons"),
    (0.45, 2.74, 0.45, 2.18, "Larger cable wheels at the wing root, with plates and bolts"),
    (-1.7, 1.17, 0.22, 1.46, "Lighter battery"),
    (-1.05, 1.87, 0.0, 1.00, "Stick and cross tube of thinner steel"),
    (1.7, 6.48, 1.87, 1.70, "Elevator weights in horns at the tailplane tips"),
    (1.85, 6.47, 0.0, 3.04, "Rudder weight in a horn on top of the fin"),
    (-2.25, 7.05, 0.0, 2.25, "Rudder built as light as the elevators"),
    (0.2, 5.93, 0.0, 1.66, "Bar under the front tube of the fin; the carbon rods in the tailplane weigh what the wood lost"),
    (-4.9, 4.283, 0.08, 1.09, "Battery, tray and main switch out of the tail"),
    (4.9, 1.17, 0.22, 1.46, "The same behind the firewall"),
    (-1.7, 2.75, 0.09, 0.90, "Main cables half as long"),
    (0.71, 2.38, 0.0, 1.85, "Second way out: release shafts, rip cords, belt cutter"),
    (0.38, 0.95, 0.0, 1.10, "Closed air box and cooling flap"),
    (0.81, 2.90, 5.00, 2.20, "Aileron tabs, rods, and more balance weight"),
    (0.76, 2.37, 0.54, 0.98, "Spring pins on the doors"),
    (0.38, 2.46, 0.27, 1.00, "Locks for the seat backs"),
    (0.06, 6.65, 0.96, 1.72, "Pads for the fins of the float kit"),
    (-1.15, 1.48, 0.0, 1.46, "Thinner dashboard board"),
    (-3.20, 2.65, 0.56, 1.75, "Thinner door and side windows"),
]
POINT_INERTIA = (1227.0, 1630.0, 2475.0)         # kg m2 about x, y, z: drawn parts as points, plus OWN for their own size
OWN = (190.0, 110.0, 270.0)                      # wings, body skins and engine as bars and boxes
FUEL_X, FUEL_Z, FUEL_Y = b2.WING_LE + 0.40 * b2.CHORD, 2.25, 0.98


def neutral_point(changed=True) -> float:
    """As in land.py, with the tailplane as drawn."""
    ar_w, span, area = b2.SPAN**2 / b2.S, *((3.794, 3.58) if changed else (3.694, 3.48))
    a_w, a_t = b3.lift_slope(ar_w), b3.lift_slope(span**2 / area)
    volume = area * (TAIL_AC - (b2.WING_LE + 0.25 * b2.CHORD)) / (b2.S * b2.CHORD)
    return 0.25 + 0.90 * volume * (a_t / a_w) * (1 - 2 * a_w / (math.pi * ar_w)) - 0.05                                  # 0.05: body and propeller


def empty_items(changed=True, plus=False) -> list:
    more = [(c[0], c[1], c[3]) for c in CHANGES]
    listed = t.BASE_EMPTY - sum(c[0] for c in more)                               # empty weight before the changes
    return [DRAWN, (listed - DRAWN[0], *UNLISTED)] + (more if changed else []) + ([(t.PLUS_EMPTY - t.BASE_EMPTY, FUEL_X, FUEL_Z)] if plus else [])


def loaded(crew, bags, fuel, changed=True, plus=False) -> dict:
    items = empty_items(changed, plus)
    if crew < 100 and bags > 40:                                                  # alone: the rest of the load goes on the folded right seat
        items, bags = items + [(bags - 40, RIGHT_SEAT_X, 1.10)], 40
    items += [(crew, b2.SEAT_X, 1.25), (bags, b2.BAG_X, 1.05), (fuel, FUEL_X, FUEL_Z)]
    m = sum(i[0] for i in items)
    x, z = (sum(i[0] * i[k] for i in items) / m for k in (1, 2))
    h = (x - b2.WING_LE) / b2.CHORD
    return dict(kg=m, x=x, z=z, h=h, margin=neutral_point(changed) - h, behind_wheels=math.degrees(math.atan2(x - t.MAIN_X, z - t.GROUND)))


RIGHT_SEAT_X = 2.35
TANK = b2.TANK_L * t.ENGINE.fuel_density
LOADS = {"two people, full bags, full tanks": (140, 40, TANK), "two people, full bags, little fuel": (140, 40, 12), "tall pilot, 40 kg of bags, little fuel": (90, 40, 12),
         "tall pilot, 40 kg behind and 30 on the right seat, little fuel": (90, 70, 12),
         "tall pilot alone, full tanks": (90, 0, TANK), "light pilot alone, full tanks": (50, 0, TANK), "light pilot alone, little fuel": (50, 0, 12)}

BIG = t.TANK_KG
PLUS_LOADS = {"two people, full bags, full tanks": (140, 40, BIG), "two people, full bags, little fuel": (140, 40, 12), "tall pilot alone, full tanks": (90, 0, BIG), "light pilot alone, full tanks": (50, 0, BIG),
              "light pilot alone, little fuel": (50, 0, 12)}

# ---------------------------------------------------------------- fin
FIN_DRAWN, FIN_NEW, FIN_AIM = 2.106, 2.145, 0.050                 # m2 of fin and rudder in the 3D model until now; 2.4 were planned
RUDDER_AREA, RUDDER_CHORD, FIN_CHORD = 0.704, 0.455, 1.25


def tau(part: float) -> float:
    """Effect of a flap of this part of the chord, thin-section theory less a quarter for the gap and thick air near the skin."""
    th = math.acos(2 * part - 1)
    return 0.75 * (1 - (th - math.sin(th)) / math.pi)


def weathercock(s_v, floats=False) -> float:
    return b3.yaw(s_v, 6.75 - b3.CG_X, b3.body_volume(b3.SIDE_B3), b2.S, b2.SPAN, floats=2 * b3.FLOAT_L / 1000 if floats else 0.0)


def rudder_power(s_v, part=0.34) -> float:
    return 0.9 * b3.lift_slope(1.55) * s_v * (6.75 - b3.CG_X) / (b2.S * b2.SPAN) * tau(part)


def side_wind(s_v, part=0.34, degrees=28.0, v_kt=None) -> dict:
    """Side wind that full rudder holds with the nose along the strip, and whether the ailerons can hold the wing down with it."""
    v = v_kt or 1.15 * stall_speed(t.BASE, t.BASE.cl_ld) / KT
    beta = math.radians(degrees) * rudder_power(s_v, part) / weathercock(s_v)
    return dict(kt=v * math.sin(min(beta, 1.2)), slip_deg=math.degrees(beta), v=v, aileron_deg=math.degrees(0.09 * beta / roll_power()[0]))         # 0.09: roll due to slip of a high wing with little dihedral, textbook


# ---------------------------------------------------------------- roll
# tab on the back edge of each aileron, moved against it by a rod from the wing. hinge and lift: thin-section theory, 0.0221 per degree and 0.46 of the aileron's lift,
# the first times 0.6 for the thick slow air at the back edge (0.4 to 0.8)
TAB = dict(y=(3.932, 5.132), ratio=20 / 36, hinge=0.0221 * 0.6, lift=0.46)


def tab_loss(y0=3.44, y1=5.89) -> float:
    """Part of the roll control that the tabs cost."""
    a, b = TAB["y"]
    return TAB["lift"] * TAB["ratio"] * (b * b - a * a) / (y1 * y1 - y0 * y0)


def aileron_hinge(tab=True, works=1.0) -> float:
    """Hinge moment of the aileron per degree. works: how well the tab works against the plan."""
    a, b = TAB["y"]
    return AILERON_PLAIN - (TAB["hinge"] * works * TAB["ratio"] * (b - a) / 2.45 if tab else 0.0)


def roll_power(part=0.2326, y0=3.44, y1=5.89, tab=True) -> tuple:
    """Rolling moment per radian of aileron (both, up and down) and damping of the roll, strip by strip, slope of the whole wing."""
    a, half = b3.lift_slope(b2.SPAN**2 / b2.S), b2.SPAN / 2
    power = a * tau(part) * b2.CHORD * (y1**2 - y0**2) / (b2.S * b2.SPAN)
    damping = 2 * a * b2.CHORD * half**3 / 3 / (b2.S * b2.SPAN) * 2 / b2.SPAN * 0.95
    return power * (1 - tab_loss() if tab else 1.0), damping


AILERON_PLAIN = 0.008                            # hinge moment per degree without the tab
AILERON_AREA, AILERON_CHORD = 0.355 * 2.45, 0.355


def left(v_kt, degrees=20.0, radius=fl.CRANK, closed=True, tab=True) -> dict:
    """Part of the aileron's effect that is left at this speed with the stick held over: the cables stretch, and the aileron twists the wing the wrong way."""
    q = 0.5 * RHO0 * (v_kt * KT) ** 2
    give = aileron_hinge(tab) * math.degrees(1) * q * AILERON_AREA * AILERON_CHORD / fl.drive(radius, stick_fixed=True)            # radians of give per radian of travel
    cable = 1 / (1 + give)
    soft = fl.flexibility(fl.box if closed else None)["f"] / (1.3558 * 3.2808**3)                                             # twist times chord squared along the aileron per N m at the tip
    torque = 0.6 * q * b2.CHORD**2 * 2.45                                                                                     # N m per radian of aileron, thin-section theory
    twist = soft / b2.CHORD**2 / 2.45 * torque / 2                                                                            # half: the torque comes in along the aileron, not at the tip
    return dict(cable=cable, wing=max(0.0, 1 - twist / tau(0.2326)), all=cable * max(0.0, 1 - twist / tau(0.2326)))


def roll(v_kt, degrees=20.0, fuel=TANK, **drive) -> dict:
    """Rolling from 30 degrees one way to 30 the other. degrees: middle of up and down travel at full stick; 25 are drawn, less is counted because the drooped side stalls first."""
    power, damping = roll_power(tab=drive.get("tab", True))
    v, q = v_kt * KT, 0.5 * RHO0 * (v_kt * KT) ** 2
    ix = POINT_INERTIA[0] + OWN[0] + fuel * FUEL_Y**2 + 2 * 0.75 * 5.9**2 + 20
    rate = 2 * v / b2.SPAN * left(v_kt, **drive)["all"] * power * math.radians(degrees) / (damping * b2.SPAN / 2) * (b2.SPAN / 2)
    lag = ix / (q * b2.S * b2.SPAN * damping * b2.SPAN / (2 * v))
    s, dt, angle, p = 0.0, 0.01, 0.0, 0.0
    while angle < math.radians(60):
        p += (rate * min(1, s / 0.3) - p) / lag * dt
        angle += p * dt
        s += dt
    return dict(rate=math.degrees(rate), lag=lag, seconds=s)


HAND = 134.0                                     # N, 30 pounds: what one hand may push sideways for a short time in the old US rules
SIDE_GRIP = 0.52                                 # hand above the pivot of the stick, m


PUSH = 300.0                                     # N, 67 pounds sideways on the grip: limit of the old US rules for a stick
STEEL = 655e6                                    # 4130 steel at breaking, away from thick welds


def stick_strength() -> dict:
    """Used part of the strength with 1.5 times the limit push: tube of the column, plate down to the link, link, cross tube."""
    m = 1.5 * PUSH * 0.476                                                          # hand to pivot
    tube = lambda d, wall: math.pi / 32 * (d**4 - (d - 2 * wall) ** 4) / d
    link = m / 0.074
    plate = link * 0.045 / (0.005 * 0.018**2 / 6)                                    # where the plate passes the slot in the floor
    return dict(column=m / tube(0.025, 0.0012) / STEEL, plate=plate / STEEL, link=link / (math.pi / 4 * (0.008**2 - 0.006**2)) / STEEL,
                cross=1.5 * 445 * 0.476 / (2 * tube(0.022, 0.0015)) / (0.6 * STEEL), link_n=link / 1.5, travel_mm=2 * 74 * math.sin(math.radians(9.8)), cable_mm=2 * 1000 * fl.CRANK * math.radians(43.2))


def side_push(v_kt, tab=True, works=1.0) -> float:
    """Newtons on the grip for full aileron."""
    return 2 * aileron_hinge(tab, works) * 20 * left(v_kt, tab=tab)["cable"] * 0.5 * RHO0 * (v_kt * KT) ** 2 * AILERON_AREA * AILERON_CHORD * 2.546 / SIDE_GRIP


def roll_by_hand(v_kt, tab=True, works=1.0) -> dict:
    """The same roll with no more than HAND newtons on the stick."""
    return roll(v_kt, 20.0 * min(1.0, HAND / side_push(v_kt, tab, works)), tab=tab)


# ---------------------------------------------------------------- pitch
S_TAIL, TAIL_AC, ELEVATOR_PART = 3.58, 6.313 + 0.25 * 0.946, 0.38
PARKED = 12.6                                    # degrees nose up on three wheels


def round_out(load, flaps=True) -> dict:
    """Elevator needed to touch down on three wheels without engine power: part of the travel."""
    c = loaded(*load)
    cl = t.BASE.cl_ld if flaps else t.BASE.cl_clean
    v = stall_speed(t.BASE, cl, c["kg"])
    cl_v = 0.92 * cl                                                              # touches just above the stall
    cm = t.CM - (0.16 if flaps else 0.0)                                          # slotted flaps push the nose down
    arm = (TAIL_AC - c["x"]) / b2.CHORD
    need = (cm + cl_v * (c["h"] - 0.25)) / (0.90 * S_TAIL / b2.S * arm)
    a_w, a_t = b3.lift_slope(b2.SPAN**2 / b2.S), b3.lift_slope(3.8)
    down = 0.5 * 2 * cl_v / (math.pi * b2.SPAN**2 / b2.S)                         # downwash, half of it left near the ground
    alpha = math.radians(PARKED) - down
    have = a_t * (alpha - tau(ELEVATOR_PART) * math.radians(25))
    delta = math.degrees((alpha - need / a_t) / tau(ELEVATOR_PART))
    return dict(tail_cl=need, up_deg=delta, used=delta / 25, kt=v / KT, tail_kt=0.95 * v / KT)


def stick(load=(140, 40, 12)) -> dict:
    """Hand and foot forces in newtons from hinge moments: 0.012 per degree for plain controls, 0.008 for the ailerons, whose nose reaches ahead of the hinge. Textbook values."""
    grip, pedal = 0.49, 0.16
    c = loaded(*load)
    q = lambda kt: 0.5 * RHO0 * (kt * KT) ** 2
    vs = stall_speed(t.BASE, t.BASE.cl_ld, c["kg"]) / KT
    ce, se = 0.359, 0.359 * 3.47
    h_el = lambda kt, d: 0.012 * d * q(kt) * se * ce * 0.9
    # more G in a pull-up: the tail meets the air at a larger angle
    v = 95.0
    per_g = c["kg"] * G / (q(v) * b2.S)
    arm = (TAIL_AC - c["x"]) / b2.CHORD
    d_el = math.degrees((c["margin"] * per_g / (0.9 * S_TAIL / b2.S * arm) + b3.lift_slope(3.8) * G * (TAIL_AC - c["x"]) / (v * KT) ** 2) / (b3.lift_slope(3.8) * tau(ELEVATOR_PART)))
    rud = 0.012 * 28 * q(1.15 * vs) * RUDDER_AREA * RUDDER_CHORD
    return dict(landing=h_el(vs, 22) * 1.47 / grip, per_g=h_el(v, d_el) * 1.47 / grip, elevator_per_g=d_el, roll_45=side_push(45), roll_90=side_push(90), pedal=rud * 1.27 / pedal)


# ---------------------------------------------------------------- spin, NACA TN 1329
def spin(load, horn=True, changed=True) -> dict:
    c = loaded(*load, changed=changed)
    m, b = c["kg"], b2.SPAN
    crew, bags, fuel = load
    ix = POINT_INERTIA[0] + OWN[0] + fuel * FUEL_Y**2 + crew * 0.27**2 + (2 * 0.75 * 5.9**2 + 20 if changed else 0)
    iy = POINT_INERTIA[1] + OWN[1] + bags * (b2.BAG_X - c["x"]) ** 2 + crew * 0.25 + fuel * 0.75 + (0.9 * 4.5**2 if changed else 0)
    mu = m / (isa_density(1524) * b2.S * b)
    # tail as drawn: the part of body and fin side below the tailplane damps; rudder outside the wake of the tailplane (lines 30 and 60 degrees up) works
    low = 0.5 * (1.702 - 1.31 + 1.66 - 1.50) * 0.62 + 0.36 * 0.17                 # m2 of body side and rudder foot under the tailplane
    damping = low * (6.65 - c["x"]) ** 2 / (b2.S * (b / 2) ** 2)
    top = 0.0
    for z in np.linspace(1.75, 3.08, 60):                                         # wind from below at 45 degrees; what lies behind the line 60 degrees up from the tailplane nose and ahead of 30 degrees from its tail is in the wake
        x0, x1 = fl.Tail.hinge_x(z), float(np.interp(z, [w[0] for w in fl.FIN], [w[2] for w in fl.FIN]))
        w0, w1 = 6.313 + (z - 1.702) / math.tan(math.radians(60)), 7.259 + (z - 1.702) / math.tan(math.radians(30))
        top += max(0.0, min(x1, w0) - x0) * (1.33 / 60) + max(0.0, x1 - max(x0, w1)) * (1.33 / 60)
    foot = 0.36 * 0.40                                                            # rudder below the tailplane is always in clean air
    power = (top * (7.0 - c["x"]) + foot * (7.1 - c["x"])) / (b2.S * b / 2)
    factor = 1e6 * damping * power
    inertia = 1e4 * (ix - iy) / (m * b * b)
    need = {mu_: np.interp(inertia, *line) for mu_, line in {6: ([-120, 20, 120], [50, 50, 380]), 10: ([-120, -60, 0, 60, 120], [200, 200, 310, 480, 670])}.items()}
    want = float(np.interp(mu, [6, 10], [need[6], need[10]]))
    return dict(mu=mu, ix=ix, iy=iy, inertia=inertia, damping=damping, unshielded=top, power=power, factor=factor, need=want, need_with_elevator=float(np.interp(mu, [6, 10], [50, 200])))


def study() -> dict:
    return dict(loads={n: loaded(*l) for n, l in LOADS.items()}, plus={n: loaded(*l, plus=True) for n, l in PLUS_LOADS.items()}, before={n: loaded(*l, changed=False) for n, l in LOADS.items()}, neutral=neutral_point(),
                fin={n: dict(area=s, plain=weathercock(s), floats=weathercock(s, True), wind=side_wind(s)) for n, s in (("before", FIN_DRAWN), ("now", FIN_NEW), ("planned", b3.S_V))},
                roll={kt: roll(kt) for kt in (45, 60, 90)}, by_hand={kt: roll_by_hand(kt) for kt in (45, 90)}, tab=dict(plain=side_push(90, False), push=side_push(90), weak=side_push(90, works=2 / 3), strong=side_push(90, works=4 / 3), loss=tab_loss(), plain_by_hand=roll_by_hand(90, False), weak_by_hand=roll_by_hand(90, works=2 / 3)), left={kt: left(kt) for kt in (45, 90)}, left_before={kt: left(kt, radius=fl.CRANK_OLD, closed=False, tab=False) for kt in (45, 90)}, landing={n: round_out(l) for n, l in LOADS.items()}, stick=stick(), strength=stick_strength(), spin={n: spin(l) for n, l in LOADS.items()})


if __name__ == "__main__":
    for k, v in study().items():
        print("==", k)
        for a, b in (v.items() if isinstance(v, dict) else [("", v)]):
            print("  ", a, {x: (round(float(y), 3) if not isinstance(y, dict) else {p: round(float(q), 2) for p, q in y.items()}) for x, y in b.items()} if isinstance(b, dict) else round(b, 3))
