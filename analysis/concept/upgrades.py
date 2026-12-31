"""Study for the next round of B3: more G, softer hard landings, larger flap angles, longer tips. Own estimates, nothing drawn yet.

The weights are for the finished parts. The strength of the frame at 5.5 G comes from frame.size() and frame.trim() with LIMIT_G, LIFT_Y and the leg loads changed.
"""
from __future__ import annotations

import math

from . import land as b2, tough as t
from .core import FT, G, KT, RHO0, climb_rate, drag, landing, replace, stall_speed, takeoff, thrust

NEW_G, NEW_FULL = 5.5, 1010.0            # G at 940 kg, and the full weight that goes with it
KG = {"Steel frame, 5.5 G and harder landings": 12.0, "Wing beams with 11 rods and thicker webs, 40 cm longer": 5.4, "Skin, ribs and rounded ends for the longer wing": 5.0,
      "Front struts with a thicker wall, bolts and wooden blocks at the struts": 1.9, "Longer dampers and their mounts": 3.5, "Tail wheel damper with 114 mm of stroke": 0.6, "Engine mount": 0.5,
      "Fixed vane in front of the flap": 2.0, "Two sticks, joined under the floor": 1.2, "Lever console between the seats": 0.6, "Foam that crushes under the seats": 0.5}
FOUND = 2.6                              # kg, struts, wheel arms and engine mount as weighed on the hollow drawing, not yet in BASE_EMPTY (docs/audit-b3.md)
EMPTY = t.BASE_EMPTY + FOUND + sum(KG.values())
GEAR = dict(up=0.20, down=0.15, spring=22e3, preload=940 / 2 * G - 22e3 * 0.15, damp=5e3, blow=17e3, stop_len=0.09, stop_k=150e3)
TIPS = dict(b=12.6, s=19.1, f0=t.BASE.f0 + 0.0095)
AIRCRAFT = replace(t.BASE, mtow=NEW_FULL, cl_ld=t.BASE.cl_ld + 0.15, cl_to=t.BASE.cl_to + 0.04, dcd_ld=0.12, **TIPS)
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


if __name__ == "__main__":
    print(row(t.BASE, t.BASE_EMPTY)); print(EMPTY, row(AIRCRAFT, EMPTY)); print({d: flap(d) for d in FLAP_CL})
