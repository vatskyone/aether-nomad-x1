"""Big soft tyres and long-travel suspension: what they do on rough ground, and what snow asks of the side supports."""
from __future__ import annotations

import math
from dataclasses import replace

from . import baseline as b
from .core import G, KT, YIELDING, cruise, takeoff
from .sizing import BY_KEY, Requirements, close

# name: (diameter m, width m, inflation kPa, extra kg against small wheels, extra cruise drag m2, extra drag with wheels down m2,
#        how far the tyre can squash in a hard landing m)
TYRES = {"Small wheels, 20 inch": (0.50, 0.20, 140, 0.0, 0.0, 0.06, 0.05),
         "Big wheels, 26 inch": (0.66, 0.25, 70, 30.0, 0.030, 0.11, 0.10),
         "Very big wheels, 31 inch": (0.79, 0.33, 40, 44.0, 0.060, 0.15, 0.13)}


HARD = 3.2  # m/s, hard landing the suspension is planned for


def travel(sink: float, tyre_squash: float, load_factor: float = 3.0) -> float:
    """Wheel travel (m) that stops a given sink speed (m/s) without passing the load factor. The wing carries two thirds of the weight.

    Efficiencies: 0.75 for a damped spring, 0.47 for a tyre (usual textbook values)."""
    third = 1 / 3
    return max(0.0, (sink**2 / (2 * G) - (0.47 * load_factor - third) * tyre_squash) / (0.75 * load_factor - third))


def hole_drop(diameter: float, width: float = 0.30) -> float:
    """How far (m) a wheel falls into a hole of the given width."""
    r = diameter / 2
    return r - math.sqrt(max(0.0, r * r - (width / 2) ** 2))


def comparison() -> list[dict]:
    """Baseline with each tyre size: at the same take-off mass, and re-sized to do the whole mission again."""
    r, c = Requirements(), BY_KEY["C"]
    main_load = b.MTOW * G * (b.centre_of_mass()[1] - b.NOSE_X) / (b.MAIN_X - b.NOSE_X) / 2
    ref, out = b.ARCH.tyre, []
    base = next(v for v in TYRES.values() if (v[0], v[1]) == ref)
    for name, (d, w, kpa, kg, f, f_down, squash) in TYRES.items():
        ac = replace(b.AIRCRAFT, tyre=(d, w), f0=b.AIRCRAFT.f0 + f - base[4], f_gear=f_down)
        sized = close(replace(c, tyre=(d, w), extra_m=c.extra_m + kg - base[3], extra_f=c.extra_f + f - base[4], f_gear_down=f_down), r)
        lph = cruise(ac, r.v_cruise_kt * KT, r.h_cruise, 0.95 * b.MTOW)
        out.append(dict(name=name, diameter=d, width=w, pressure_kpa=kpa, contact_cm2=1e4 * main_load / (1000 * kpa), hole_drop_cm=100 * hole_drop(d),
                        travel_normal_cm=100 * travel(2.5, squash), travel_hard_cm=100 * travel(HARD, squash), chosen=(d, w) == ref,
                        run={s: takeoff(ac, s)["run"] for s in ("short grass", *YIELDING)}, l_100km=lph["l_100km"],
                        useful=b.MTOW - b.EMPTY - b.GROWTH * (kg - base[3]), sized_mtow=sized["mtow"], sized_l_100km=sized["l_100km"]))
    return out


def snow_support() -> dict:
    """On a hard flat surface the keel is a knife edge. How far does the aircraft lean before something else touches?"""
    tip = (b.SPAN / 2, b.WING_Z + b.SPAN / 2 * math.tan(math.radians(2)))
    q, chine = b.SPONSON, b.HULL[5]
    lean = {name: math.degrees(math.atan2(z, y)) for name, (y, z) in
            {"wing tip": tip, "side float": (q["y1"], q["z_out"]), "hull edge": (chine[3], chine[2])}.items()}
    sole = sum(2 * (q["y1"] - q["y0"]) * min(1.0, 4 * u, 3 * (1 - u)) for u in ((i + 0.5) / 400 for i in range(400))) / 400 * (q["x1"] - q["x0"])
    weight, tan20, sink = b.MTOW * G, math.tan(math.radians(20)), {}
    for kpa in (3, 5, 10):                                # bearing strength of soft, settled and firm snow
        def depth(carried):                               # 2.4 m of hull length carries what the side soles do not
            half = max(0.0, weight / (1000 * kpa) - carried) / 2.4 / 2
            return dict(depth_cm=100 * min(half, 0.6) * tan20, enough=half <= 0.6)
        sink[kpa] = dict(hull_only=depth(0.0), with_side_soles=depth(sole))
    return dict(lean_deg=lean, first_contact=min(lean, key=lean.get), sole_area_m2=sole, sole_pressure_kpa=0.8 * weight / sole / 1000, sink=sink)
