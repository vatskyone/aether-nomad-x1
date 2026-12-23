"""The aircraft versions for the flight simulator, with the newest figures: python3 -m concept.sim writes simulator/versions.js."""
from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

from . import b3, b3plus, b3x, land as b2, tough as t

FILE = Path(__file__).parents[2] / "simulator" / "versions.js"
OLD = dict(limitG=3.8, minG=1.5, sink=3.2, rudder=24.0, rudderPart=0.235, blades=3)
NEW = dict(limitG=t.LIMIT_G, minG=0.4 * t.LIMIT_G, sink=4.5, rudder=28.0, rudderPart=0.30, blades=2)


def fleet() -> dict:
    simple = replace(t.BASE, name="Portage B3, simple propeller", prop=b3.SIMPLE.prop)
    lighter = b2.GROWTH * (b3.PROPELLER_KG["light"] - b3.PROPELLER_KG["simple"])
    long_g = round(t.long_g(), 2)
    rows = [("B2", b2.AIRCRAFT, b2.EMPTY, b2.S_V, b3.SIDE_B2, b2.TANK_L, OLD), ("B3", t.BASE, t.BASE_EMPTY, b3.S_V, b3.SIDE_B3, b2.TANK_L, NEW), ("B3, simple propeller", simple, t.BASE_EMPTY - lighter, b3.S_V, b3.SIDE_B3, b2.TANK_L, NEW),
            ("B3 Plus", t.PLUS, t.PLUS_EMPTY, b3.S_V, b3.SIDE_B3, b3plus.TANK_L, NEW | dict(limitG=long_g, minG=0.4 * long_g)), ("B3-X", b3x.AIRCRAFT, b3x.EMPTY, b3.S_V, b3x.SIDE, b2.TANK_L, OLD)]
    versions, refs = [], {}
    for name, ac, empty, fin, side, tank, more in rows:
        kw = dict(tail=b3x.TAIL_WHEEL, wing_z=b3x.WING_Z) if name == "B3-X" else {}
        versions.append(b3.export(name, ac, empty, fin, side, **kw) | dict(tank=tank) | more)
        refs[name] = b3.reference(ac)
    return dict(versions=versions, refs=refs)


def write() -> None:
    data = json.dumps(fleet(), indent=1, default=float)
    FILE.write_text("/* Written by analysis/concept/sim.py. Do not edit. */\n(typeof window !== 'undefined' ? window : globalThis).X1Versions = " + data + ";\nif (typeof module !== 'undefined') module.exports = globalThis.X1Versions || window.X1Versions;\n")


if __name__ == "__main__":
    write()
