"""Strength of the small locks and of the aileron tabs: door pins with their guides, the lock of the folding seat back, tab, rod and hinge.

Loads: air on the door at the design dive speed; 1.5 G sideways for people (old 14 CFR 23.561, already a breaking load); 500 N at the top of a seat back, my own limit;
a person leaning back in a 4.2 G pull-up; the air on a tab. Play and frequency of the tab: FAA AC 23.629-1B and the CAA report 45 it points to.
Lengths in mm, forces in N, stresses in MPa. Shares are parts of the breaking load at 1.5 times the load in use, plus 15 % for joints, as in joints.py.
"""
from __future__ import annotations

import math

from . import flutter as fl
from .joints import ALU, BOLT_PULL, BOLT_SHEAR, FACTOR, FIT, PIN_YIELD, PLATE, bolt

RHO, KT = 1.225, 0.514444
DIVE_Q = 0.5 * RHO * (fl.DIVE * KT) ** 2                  # Pa

# ---------------------------------------------------------------- doors
DOOR = dict(area=0.70 * 1.10, suction=1.0)                 # m2; pull of the air as a share of the pressure ahead: a guess on the careful side
PERSON = 90.0
# hole: height in the middle of the block that takes the pin; low, high: middle of the two guides on the door; loose: play on the diameter in the guides
PIN_OLD = dict(d=9.0, hole=951.0, low=None, high=1008.0, loose=5.0)
PIN = dict(d=9.0, hole=951.0, low=968.0, high=1026.0, loose=0.4)
COLUMN = dict(wide=11.0, deep=17.0, high=1006.0)           # aluminium post that carries the lower guide
SCREWS = (1014.0, 1042.0)
INSERT, CORE, FOAM_SHEAR = 70.0, 20.0, 0.76               # birch plywood square in the foam of the door sill, side and thickness; foam of 60 kg/m3


def door_loads() -> dict:
    """Load in use on one pin when the main latch is open and the hinge on top carries half."""
    air = DIVE_Q * DOOR["area"] * DOOR["suction"] / 2 / 2
    return dict(air=air, person=PERSON * 9.81 * 1.5 / 2 / FACTOR)


def door(p=PIN, force=None) -> dict:
    f = (max(door_loads().values()) if force is None else force) * FACTOR * FIT
    strong = 0.0982 * PIN_YIELD * p["d"] ** 3 * PLATE
    if p["low"] is None:                                    # only the top of the pin is held
        return dict(bending=f * (p["high"] - p["hole"]) / strong, shear=f / (math.pi * p["d"] ** 2 / 4 * BOLT_SHEAR))
    low = f * (p["high"] - p["hole"]) / (p["high"] - p["low"])
    post = low * (COLUMN["high"] - p["low"]) / (COLUMN["wide"] * COLUMN["deep"] ** 2 / 6) / ALU
    pull = f * (SCREWS[1] - p["hole"]) / (SCREWS[1] - SCREWS[0])
    return dict(bending=f * (p["low"] - 6 - p["hole"]) / strong, shear=low / (math.pi * p["d"] ** 2 / 4 * BOLT_SHEAR), post=post,
                screws=pull / (0.75 * math.pi * 5.0**2 / 4 * BOLT_PULL), insert=pull / (4 * INSERT * CORE * FOAM_SHEAR))


def spring(kg=0.10, up=4.0, friction=2.0) -> float:
    """Push that each spring needs to keep its half of the bar down when the aircraft is thrown down with this many G."""
    return kg * 9.81 * up * friction


# ---------------------------------------------------------------- seat back
SEAT_PUSH, BACK = 500.0, 653.0                             # N at the top of the back, mm from pivot to top
SIDE = (20.0, 1.65)                                        # side tube of the back: outside, wall
LOW = (16.0, 1.25)                                         # cross tube near the pivot
SHAPE = 1.2                                                # a round tube of soft steel bends further than the elastic sum says
SEAT_OLD = dict(locks=1, radius=27.0, d=8.0, plate=(3.0, 12.0, 6.0, PLATE))
SEAT = dict(locks=2, radius=25.0, d=8.0, plate=(4.0, 18.0, 9.0, PLATE))
EAR = (5.0, 20.0, 10.0, PLATE)
STOP = dict(radius=39.0, contact=(4.0, 8.0), ear=(5.0, 20.0))


def tube_z(d, w) -> float:
    return math.pi / 32 * (d**4 - (d - 2 * w) ** 4) / d


def seat(s=SEAT, push=SEAT_PUSH, locks=None) -> dict:
    n = locks or s["locks"]
    m = push * BACK / n
    out = dict(pin=bolt(m / s["radius"], s["d"], EAR, s["plate"], single=True)["worst"], pivot=bolt(m / s["radius"] + push / 2, 10.0, EAR, (s["plate"][0], 28.0, 14.0, PLATE), single=True)["worst"],
               side=m * FACTOR / (tube_z(*SIDE) * SHAPE * PLATE))
    if n == 1:                                              # the free side has to pass its half through the cross tube
        out["twist"] = m / 2 * FACTOR / (2 * tube_z(*LOW) * 0.6 * PLATE)
    return out


def lean(g=4.2) -> dict:
    """Someone leans back while the aircraft pulls up: 60 % of the body, back tilted by 17.8 degrees, and pushes 150 N on the pedals."""
    m = (0.6 * PERSON * 9.81 * g * math.sin(math.radians(17.8)) + 150) * 350
    f = m / 2 / STOP["radius"] * FACTOR * FIT
    return dict(contact=f / (STOP["contact"][0] * STOP["contact"][1] * 1.5 * PLATE), ear=f / (STOP["ear"][0] * STOP["ear"][1] * 0.6 * PLATE), side=m / 2 * FACTOR / (tube_z(*SIDE) * SHAPE * PLATE))


# ---------------------------------------------------------------- aileron tab
TAB = dict(span=1200.0, chord=72.0, kg=0.150, arm=36.0, rod=(5.0, 283.0), wire=2.4, hinges=4, horn=(2.0, 16.0), pressure=0.8, grab=100.0)
PLAY_OLD = dict(wire=1.6, rod=2.8)                          # mm: play on the diameter, wire in both halves of the hinge, both ends of the rod
PLAY = dict(wire=0.10, rod=0.05)                            # holes reamed to fit, rod ends of the kind without play
SKIN = dict(t=0.25, g=3500.0, box=930.0, round=150.0)       # glass cloth: thickness, shear stiffness; area and way round the hollow of the tab


def tab() -> dict:
    t = TAB
    air = DIVE_Q * t["pressure"] * t["span"] * t["chord"] / 1e6
    turn = max(air * 0.4 * t["chord"], t["grab"] * t["chord"])                                  # N mm about the hinge: air at speed, or a hand on the back edge
    rod = turn / t["arm"]
    need = rod * FACTOR * FIT
    d, length = t["rod"]
    crush = math.pi**2 * 205e3 * math.pi * d**4 / 64 / length**2
    horn = need * t["arm"] / (t["horn"][0] * t["horn"][1] ** 2 / 6) / 290
    wire = max(air * 0.4, t["grab"]) * FACTOR * FIT / (2 * math.pi * t["wire"] ** 2 / 4 * 0.6 * 505)   # one hinge takes 40 %, 304 stainless
    skin = turn / 2 * FACTOR / (2 * SKIN["box"] * SKIN["t"]) / 40
    inertia = t["kg"] * 30.0**2 / 1e6                                                                 # kg m2
    horn_k = 3 * 70e3 * t["horn"][0] * t["horn"][1] ** 3 / 12 / t["arm"] ** 3
    rod_k = 205e3 * math.pi * d**2 / 4 / length
    k = 1 / (1 / horn_k + 1 / rod_k) * t["arm"] ** 2 / 1000                                             # N m per radian
    gj = 4 * SKIN["box"] ** 2 * SKIN["g"] * SKIN["t"] / SKIN["round"] / 1e6                              # N m2
    half = t["span"] / 2000
    twist_hz = math.sqrt(gj / (inertia / (2 * half))) / (4 * half)
    return dict(air=air, rod=rod, bends=need / crush, horn=horn, wire=wire, skin=skin, hz=math.sqrt(k / inertia) / 2 / math.pi, twist_hz=twist_hz, need_hz=2000 / 60)


def play(p=PLAY) -> float:
    """Movement of the back edge with the aileron held, as a share of the tab behind its hinge. At most 1 % for a tab this long."""
    return (p["wire"] + (p["wire"] + p["rod"]) * TAB["chord"] / TAB["arm"]) / TAB["chord"]


def thrown_bags(kg=30.0, arm=0.33) -> float:
    """G that bags on the folded back may pull upwards before the back is pushed harder than SEAT_PUSH."""
    return SEAT_PUSH * BACK / 1000 / (kg * 9.81 * arm)


def study() -> dict:
    return dict(q=DIVE_Q, loads=door_loads(), door_old=door(PIN_OLD), door=door(), one_pin=door(force=2 * max(door_loads().values())), spring=spring(),
                seat_old=seat(SEAT_OLD), seat=seat(), one_lock=seat(locks=1), lean=lean(), tab=tab(), play_old=play(PLAY_OLD), play=play(), bags_g=thrown_bags())


if __name__ == "__main__":
    for name, x in study().items():
        print(name, {k: round(v, 3) for k, v in x.items()} if isinstance(x, dict) else round(x, 4))
