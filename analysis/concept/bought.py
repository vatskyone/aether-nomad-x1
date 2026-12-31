"""Bought parts instead of guesses: main wheels with brakes, the step in the axle that they need, and the rescue parachute. Data from the makers' lists, checks by hand formulas. An engineer has to redo them."""
from __future__ import annotations

import math

import numpy as np

from . import fatigue, flutter, frame as f, joints as j, tough as t
from .core import G, KT, stall_speed

LB, INCH = 0.45359237, 0.0254
# Grove 66-152, aluminium, 6 inch, one wheel with disc and brake. Aircraft Spruce catalogue 2027, p. 275
WHEEL = dict(kg=11.15 * LB, carries=1750 * LB, energy=206406 * 1.35582, torque=7735 * 0.112985, axle=1.5 * INCH, first_guess=8.8)
WHEEL_MAGNESIUM = 9.90 * LB
ROLL_R = 0.335                      # m, axle above the ground with the soft tyre pressed flat a little: own estimate
# Galaxy GRS 6 800-990 SDS, soft pack B2: allowed up to 1,050 kg at 315 km/h. The curve below is for 990 kg
CHUTE = dict(kg=21.7, spread=0.04, most=1050.0, kmh=315.0, tray=1.5, first_guess=28.6, pack=(0.55, 0.38, 0.21), sink=(7.1, 7.9))
CHUTE_CURVE = ((95, 34.1), (170, 36.8), (220, 37.0), (270, 41.0), (315, 47.4))     # km/h, kN
BIG_CHUTE = dict(kg=28.9, most=1190.0, sink=(5.6, 6.2))
STEP_NOTCH = 1.5                    # stress at the round step in the axle against a smooth bar: 5 mm radius, textbook charts give 1.3 to 1.5


def chute_kn(kt: float) -> float:
    return float(np.interp(kt * KT * 3.6, *zip(*CHUTE_CURVE)))


def chute_kg() -> float:
    return CHUTE["kg"] * (1 + CHUTE["spread"]) + CHUTE["tray"]


def tube_kg(d, bore, length) -> float:
    return 7850 * math.pi / 4 * (d**2 - bore**2) * length


def axle_kg() -> tuple:
    """Before and now."""
    s, (a, b), (y, d, bore) = f.section(*j.ARM["axle"]), j.AXLE["ends"], j.AXLE["step"]
    inside = s["d"] - 2 * s["w"]
    return tube_kg(s["d"], inside, (b - a) / 1000), tube_kg(s["d"], inside, (y - a) / 1000) + tube_kg(d / 1000, bore / 1000, (b - y) / 1000)


def axle_step() -> dict:
    """The thin end of the axle, where the bearings sit: strength in the hardest cases, and wear by small loads."""
    y, d, bore = j.AXLE["step"]
    d, bore = d / 1000, bore / 1000
    z, a = math.pi / 32 * (d**4 - bore**4) / d, math.pi / 4 * (d**2 - bore**2)
    used, worst = 0.0, ""
    for name, (w, p, first, *_) in j.arm_cases().items():
        m = np.cross(np.array(p, float) / 1000 - (1.680, y / 1000, 0.370), w)
        s = math.hypot(math.hypot(m[0], m[2]) / z / f.PLASTIC + abs(w[1]) / a, math.sqrt(3) * 2 * math.hypot(w[0], w[2]) / a)     # highest bending and highest shear are not at the same place: cautious
        q = max(s * f.FACTOR / j.HARD, s * first / j.HARD_YIELD)
        if q > used:
            used, worst = q, name
    q = fatigue.arm_answers(None)
    ends = sorted((at[1], s) for g, at, w, s in q["places"] if g == "axle")
    part = (y - ends[0][0]) / (ends[-1][0] - ends[0][0])
    thick = f.section(*j.ARM["axle"])["z"] / z
    shape = ((1 - part) * ends[0][1] + part * -ends[-1][1]) * thick * STEP_NOTCH       # the forces at the two ends of a bar are counted in opposite directions
    knee = lambda x: fatigue.MIDDLE * np.where(x > fatigue.HARD_PIN * 0.737, 2e6 * (fatigue.HARD_PIN / np.maximum(x, 1e-3)) ** 3, 5e6 * (fatigue.HARD_PIN * 0.737 / np.maximum(x, 1e-3)) ** 5)
    gone = 0
    for _, n, m in fatigue._moments(fatigue.events(), q["units"]):
        x = shape @ m.T
        gone = gone + n / knee(x.max(-1) - x.min(-1))
    return dict(used=used, case=worst, landings=1 / float(np.max(gone)))


def wheels() -> dict:
    out = {}
    for name, ac in (("B3", t.BASE), ("B3 Plus", t.PLUS)):
        v = 1.15 * stall_speed(ac, ac.cl_ld)
        out[name] = dict(load=ac.mtow / 2 / WHEEL["carries"], energy=0.5 * ac.mtow * v**2 / 2 / WHEEL["energy"], v_kt=v / KT, slows=2 * WHEEL["torque"] / ROLL_R / ac.mtow / G)
    return out


def drawn() -> dict:
    """What the drawing gains, kg for both sides together."""
    a = axle_kg()
    return dict(wheels=2 * (WHEEL["kg"] - WHEEL["first_guess"]), axle=2 * (a[1] - a[0]), bracket=0.2, chute=chute_kg() - CHUTE["first_guess"])


def study() -> dict:
    return dict(wheels=wheels(), axle=axle_step(), kg=drawn(), chute=dict(kg=chute_kg(), red=chute_kn(flutter.NEVER), dive=chute_kn(flutter.DIVE), counted=f.CHUTE / 1000))


if __name__ == "__main__":
    for k, v in study().items():
        print(k, v)
