"""Study for the next round of B3: more G, softer hard landings, larger flap angles, longer tips, turbo kit. Own estimates.

The weights are for the finished parts. The strength of the frame at 5.5 G comes from frame.size() and frame.trim() with LIMIT_G, LIFT_Y and the leg loads changed.
"""
from __future__ import annotations

import math

from . import land as b2, tough as t
from .core import FT, G, KT, RHO0, climb_rate, drag, landing, replace, stall_speed, takeoff, thrust

NEW_G, NEW_FULL = 5.5, 1020.0            # G at 940 kg, and the full weight that goes with it
# the harder landings, the two sticks and the new levers are drawn and counted in tough.py. This is what is left of the study
KG = {"Steel frame for 5.5 G": 6.0, "Wing beams with 11 rods and thicker webs, 40 cm longer": 5.4, "Skin, ribs and rounded ends for the longer wing": 5.0,
      "Front struts with a thicker wall, bolts and wooden blocks at the struts": 1.9}
EMPTY = t.BASE_EMPTY + sum(KG.values())
TIPS = dict(b=12.6, s=19.1, f0=t.BASE.f0 + 0.0095)
AIRCRAFT = replace(t.BASE, mtow=NEW_FULL, **TIPS)
# turbo kit: gives back the air that is missing up high, never more than at sea level. Crank up to TURBO_HIGH m, then the air gets thin again
TURBO_KG, TURBO_HIGH, TURBO_FUEL = 25.0, 4500.0, 1.02
TURBO = replace(t.BASE, engine=replace(t.BASE.engine, crit_alt=TURBO_HIGH, bsfc=TURBO_FUEL * t.BASE.engine.bsfc))
# highest lift with the flap at this angle, one plain slot. Best at about 40 to 50 degrees, then the air lets go of the flap: own reading of old tunnel tests
FLAP_CL = {40: 2.434, 50: 2.46, 60: 2.43, 80: 2.30}


def ceiling(ac, m, climb=0.508) -> float:
    """Height in feet where 100 ft per minute of climb are left."""
    lo, hi = 0.0, 14000.0
    for _ in range(25):
        x = (lo + hi) / 2
        lo, hi = (x, hi) if climb_rate(ac, x, m) > climb else (lo, x)
    return lo / FT


def flap(degrees) -> dict:
    """Full weight, flap at this angle: stall, slope with the engine idling, climb if the pilot adds full power with the flap still down."""
    d = t.BASE.dcd_ld * (math.sin(math.radians(degrees)) / math.sin(math.radians(40))) ** 2
    a = replace(t.BASE, cl_ld=FLAP_CL[degrees], dcd_ld=d)
    v = 1.25 * stall_speed(a, a.cl_ld)
    r = drag(a, v, RHO0, a.mtow, d * a.s)
    return dict(stall=stall_speed(a, a.cl_ld) / KT, slope=math.degrees(math.atan(r / (a.mtow * G))), climb=(thrust(119e3, v, RHO0, a.prop) - r) * v / (a.mtow * G), run=landing(a)["run"] / FT)


def row(ac, empty) -> dict:
    two = empty + 140 + 43
    return dict(stall=stall_speed(ac, ac.cl_ld) / KT, stall_two=stall_speed(ac, ac.cl_ld, two) / KT, run=takeoff(ac)["run"] / FT, run_two=takeoff(ac, m=two)["run"] / FT, land=landing(ac)["run"] / FT, land_two=landing(ac, m=two)["run"] / FT,
                climb=climb_rate(ac, 0, ac.mtow), ceiling=ceiling(ac, ac.mtow), ceiling_two=ceiling(ac, two), nm=t.plus.range_nm(ac, empty, b2.TANK_L, 180)[1])


def turbo() -> dict:
    """Same full weight with and without the kit, so the kit takes the place of 25 kg of fuel or bags."""
    m, hot = t.BASE.mtow, 20.0
    get = lambda ac, e: dict(sea=climb_rate(ac, 0, m), high=climb_rate(ac, 1500, m, d_temp=hot), top=climb_rate(ac, 3000, m, d_temp=hot), ceiling=ceiling(ac, m), nm=t.plus.range_nm(ac, e, b2.TANK_L, 180)[1],
                             run=takeoff(ac, h=1500, m=m, d_temp=hot)["run"], load=m - e)
    # squeezing the air heats it: how warm it reaches the engine, and what the exhaust side sees
    p, tk = (1 - 2.25577e-5 * TURBO_HIGH) ** 5.25588, 288.15 - 0.0065 * TURBO_HIGH + hot
    return dict(without=get(t.BASE, t.BASE_EMPTY), fitted=get(TURBO, t.BASE_EMPTY + TURBO_KG), squeeze=1 / p, air_in=tk * (1 + ((1 / p) ** 0.2857 - 1) / 0.65) - 273.15)


if __name__ == "__main__":
    print(row(t.BASE, t.BASE_EMPTY)); print(EMPTY, row(AIRCRAFT, EMPTY)); print({d: flap(d) for d in FLAP_CL}); print(turbo())
