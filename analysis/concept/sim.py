"""The aircraft versions for the flight simulator, with the newest figures: python3 -m concept.sim writes simulator/versions.js."""
from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

from . import b3, b3plus, b3s, b3x, handling, land as b2, tailwheel, tough as t, upgrades

FILE = Path(__file__).parents[2] / "simulator" / "versions.js"
OLD = dict(limitG=3.8, minG=1.5, sink=3.2, rudder=24.0, rudderPart=0.235, blades=3)
FIN = handling.FIN_NEW                                                         # m2 of fin and rudder as drawn
FULL_G = round(t.LIMIT_G * 940 / t.FULL, 2)                                    # the wing is sized for LIMIT_G at 940 kg
NEW = dict(limitG=FULL_G, minG=0.4 * FULL_G, sink=t.HARD_SINK, rudder=28.0, rudderPart=0.30, blades=2)


def floats() -> dict:
    """The two floats of B3-S. stepAt: keel at the step, seen from the centre of mass, forward and up."""
    h = b3s.heights()
    return dict(beam=b3s.BEAM, fore=b3s.FORE, aft=b3s.AFT, depth=b3s.DEPTH, step=b3s.STEP, rise=b3s.RISE, tailUp=b3s.TAIL_UP, volume=b3s.VOLUME, gap=b3s.GAP, set=b3s.SET, rest=b3s.rest(b3s.M)["trim"],
                draft=b3s.rest(b3s.M)["water"], stepAt=[b3s.CG_X - b3s.STEP_X, -b3s.cg_height()], worse=b3s.WATER_FACTOR, planeX=list(b3s.PLANE_X), plane6=list(b3s.PLANE_6), plane8=list(b3s.PLANE_8))


# main wheels: how far they hang below the zero line, then arm and tyre one after the other, for one side in N and m
LEGS = dict(free=round(t.GEAR_NEW["down"] - t.GROUND, 3), travel=t.GEAR_NEW["up"] + t.GEAR_NEW["down"], tyre=150e3, stopAt=t.GEAR_NEW["up"] + t.GEAR_NEW["down"] - t.GEAR_NEW["stop_len"], **{k: round(t.GEAR_NEW[k]) for k in ("spring", "preload", "damp", "blow")}, stop=t.GEAR_NEW["stop_k"])
TURBO = dict(kg=upgrades.TURBO_KG, high=upgrades.TURBO_HIGH, fuel=upgrades.TURBO_FUEL)
TAIL = tailwheel.simulator()           # the new tail wheel: free point, spring, damper and linkage


def fleet() -> dict:
    simple = replace(t.BASE, name="Portage B3, simple propeller", prop=b3.SIMPLE.prop)
    lighter = b2.GROWTH * (b3.PROPELLER_KG["light"] - b3.PROPELLER_KG["simple"])
    long_g = round(t.long_g(), 2)
    rows = [("B2", b2.AIRCRAFT, b2.EMPTY, b2.S_V, b3.SIDE_B2, b2.TANK_L, OLD), ("B3", t.BASE, t.BASE_EMPTY, FIN, b3.SIDE_B3, b2.TANK_L, NEW), ("B3, simple propeller", simple, t.BASE_EMPTY - lighter, FIN, b3.SIDE_B3, b2.TANK_L, NEW),
            ("B3 Plus", t.PLUS, t.PLUS_EMPTY, FIN, b3.SIDE_B3, b3plus.TANK_L, NEW | dict(limitG=long_g, minG=0.4 * long_g, sink=5.3)), ("B3-X", b3x.AIRCRAFT, b3x.EMPTY, b3.S_V, b3x.SIDE, b2.TANK_L, OLD)]
    versions, refs = [], {}
    for name, ac, empty, fin, side, tank, more in rows:
        kw = dict(tail=b3x.TAIL_WHEEL, wing_z=b3x.WING_Z) if name == "B3-X" else dict(tail=TAIL["point"]) if more is not OLD else {}
        versions.append(b3.export(name, ac, empty, fin, side, **kw) | dict(tank=tank) | more | (dict(tailGear=TAIL, legs=LEGS, turbo=TURBO, mainX=round(t.MAIN_X, 4)) if more is not OLD else {}))
        if more is not OLD:
            c = handling.loaded(140, 20, 60, plus=name == "B3 Plus")
            versions[-1]["cg"] = [round(c["x"], 3), round(c["z"], 2)]              # as drawn, two people with some bags and fuel
        refs[name] = b3.reference(ac)
    sea = b3s.aircraft()
    row = b3.export("B3-S", sea, b3s.EMPTY, FIN, b3.SIDE_B3) | dict(tank=b2.TANK_L) | NEW | dict(sink=2.5, tailDrag=0.0, turbo=TURBO, floats=floats())
    row["cg"] = [b3s.CG_X, 1.22]                                             # the floats bring the centre of mass down
    row["cnBeta"] = b3s.stability()["yaw_wheels"]                   # the extra fins of the float kit bring back what the floats take
    versions.append(row)
    runs = {k: b3s.run(**v) for k, v in dict(calm={}, lake=dict(h=1500), hot=dict(h=1500, hot=20)).items()}
    refs["B3-S"] = b3.reference(sea) | dict(water={k: v["run"] for k, v in runs.items()}, waterOver=runs["calm"]["over"], waterLanding=b3s.stop()["run"])
    return dict(versions=versions, refs=refs)


def write() -> None:
    data = json.dumps(fleet(), indent=1, default=float)
    FILE.write_text("/* Written by analysis/concept/sim.py. Do not edit. */\n(typeof window !== 'undefined' ? window : globalThis).X1Versions = " + data + ";\nif (typeof module !== 'undefined') module.exports = globalThis.X1Versions || window.X1Versions;\n")


if __name__ == "__main__":
    write()
