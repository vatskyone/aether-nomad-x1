"""Writes docs/registers/assumptions.csv from the values the model really uses, so the two cannot disagree."""
from __future__ import annotations

import csv
from pathlib import Path

from . import baseline as b
from . import core, cost, ideas, wheels
from .benchmarks import ENGINE_CHOICE
from .sizing import BY_KEY, DRY_KG, WHEELS_F, WHEELS_KG, Requirements
from .uncertainty import SPREAD

EST, FIT, RES, CHOICE = "own estimate", "fitted to published aircraft", "research files", "design choice"


def rows() -> list[tuple]:
    """(group, assumption, value, unit, basis, confidence, how to replace it with something better)"""
    r, c, out = Requirements(), BY_KEY["C"], []
    add = lambda *x: out.append(x)
    weigh, tow, quote = "weigh real parts", "tow and flight test of the quarter-scale model", "written quote"
    for name, value, unit in (("people and bags", r.payload, "kg"), ("range with that load", r.range_nm, "nm"), ("reserve", r.reserve_h * 60, "min"),
                              ("cruise speed", r.v_cruise_kt, "kt"), ("cruise height", r.h_cruise, "m"), ("stall speed, landing flap", r.vs0_kt, "kt"),
                              ("grass take-off run", r.land_run, "m"), ("water take-off run", r.water_run, "m"), ("climb at sea level", r.climb, "m/s")):
        add("Mission used for sizing", name, value, unit, CHOICE, "to confirm", "builder's decision at gate 0")
    for name, value, unit, basis, conf, how in (
            ("body and engine-pod drag area at 800 kg", c.body_f, "m2", FIT, "medium", "flight test, or wind tunnel on the model"),
            ("hull structure at 800 kg", c.body_m, "kg", FIT, "low", "weigh the hull test section"),
            ("wing mass per area", c.wing_density, "kg/m2", FIT, "medium", weigh), ("wing profile drag coefficient", c.wing_cd, "-", EST, "medium", "flight test"),
            ("wing struts, drag area", c.strut_f, "m2", EST, "medium", "flight test"),
            ("basic landing gear, share of take-off mass", c.gear_frac, "-", EST, "low", weigh),
            ("side floats, extra mass", c.extra_m - WHEELS_KG - DRY_KG, "kg", EST, "low", weigh), ("side floats, extra drag area", c.extra_f - WHEELS_F, "m2", EST, "low", "wind tunnel on the model"),
            ("tail foam, seals and water sensors", DRY_KG, "kg", "0.22 m3 of closed-cell foam at 24 kg/m3", "medium", weigh),
            ("big wheels, arms and springs, extra mass", WHEELS_KG, "kg", "tyre masses from dealers, rest own estimate", "low", weigh),
            ("open wheel arches in flight, extra drag area", WHEELS_F, "m2", "speed loss reported for exposed big tyres", "low", "wind tunnel on the model"),
            ("mass the structure is sized for", b.DESIGN_MASS, "kg", CHOICE, "to confirm", "engineer's review"),
            ("propeller loss behind the cabin", 1 - c.prop_install, "-", EST, "low", "engine test stand and flight test"),
            ("lift coefficient, take-off flap", c.cl_to, "-", FIT, "medium", "tufts and stall tests"), ("lift coefficient, landing flap", c.cl_ld, "-", FIT, "medium", "tufts and stall tests"),
            ("growth margin on empty mass", b.GROWTH - 1, "-", "practice; two finished amphibians came out 14 % heavy", "medium", "weekly mass log"),
            ("hull hump resistance, 1 = normal stepped hull", c.hump_factor, "-", FIT, "low", tow),
            ("planing trim", core.PLANING_TRIM, "deg", EST, "medium", tow), ("correction on land runs", core.LAND_RUN_FACTOR, "-", FIT, "medium", "measured runs")):
        add("Aircraft", name, round(value, 4), unit, basis, conf, how)
    for name, mu in core.MU.items():
        add("Rolling or sliding friction", name, mu, "-", EST if "snow" in name else "textbook values", "low" if "snow" in name or "soft" in name else "medium", "drag a loaded wheel or shoe with a spring scale")
    add("Rolling or sliding friction", "tyre size effect on soft ground", "0.04 + (value - 0.04) x load / tyre area", "", "Wismer and Luth 1973, off-road wheels", "medium", "drag test with both tyre sizes on the same sand")
    for name, (d, w, kpa, kg, f, f_down, squash) in wheels.TYRES.items():
        add("Tyres", name, f"{d:g} x {w:g} m; {kpa:g} kPa; {kg:+g} kg; {f:+g} m2 drag folded; squashes {100 * squash:.0f} cm in a hard landing", "", "dealers' lists and own estimate", "low", "weigh one tyre and squash it with a jack and a scale")
    for e in ENGINE_CHOICE:
        add("Engines", e.name, f"{e.p_to:g} / {e.p_mc:g} kW; {e.m_inst:g} kg installed; {e.bsfc:g} kg/kWh; USD {e.price:g}", "", RES, "medium", quote)
    for name, (lo, mid, hi) in SPREAD.items():
        add("Spread used for honest ranges", name.replace("_", " "), f"{lo:g} / {mid:g} / {hi:g}", "low / likely / high", EST if "model" not in name else "errors found in validate.py", "medium", "each gate narrows it")
    for name, kg, f, kw, _, change, _ in ideas.AIDS:
        extra = "".join(f"; {k} {v:g}" for k, v in change.items())
        add("Take-off aids", name, f"{kg:g} kg; {f:g} m2 drag; {kw:g} kW on the main propeller{extra}", "", EST, "low", quote)
    add("Batteries", "energy per kilogram of finished pack", 0.17, "kWh/kg", RES, "medium", "supplier data sheet")
    add("Batteries", "usable share of the pack", 0.85, "-", EST, "medium", "bench test")
    add("Batteries", "electric car pack, for comparison", "75 kWh; 480 kg", "", EST, "medium", "data sheet")
    for a in ideas.equipment_archs()[:-1]:
        d = a[1]
        add("Equipment options", a[0], f"{d.extra_m - c.extra_m:+g} kg; {d.extra_f + d.strut_f - c.extra_f - c.strut_f:+.3f} m2 drag; wing {d.wing_density:g} kg/m2", "", EST, "low", "drawing and weighed parts")
    o = cost.diy_owner(0)
    for name, value, unit in (("road petrol", o.fuel_price, "USD/L"), ("new engine", o.engine_price, "USD"), ("engine overhaul interval", o.tbo_h, "h"), ("trailer storage at home", o.storage, "USD/year"),
                              ("liability insurance", o.liability, "USD/year"), ("yearly inspection, own work", o.inspection, "USD/year"), ("airframe parts and care, own work", o.airframe_h, "USD/h"),
                              ("propeller reserve", o.prop_h, "USD/h"), ("parachute, databases, registration", o.fixed_other, "USD/year")):
        add("Cost of flying", name, value, unit, EST, "low", quote)
    for item, lo, mid, hi, thrifty, _ in cost.BUILD:
        add("Cost of building", item, f"{lo} / {mid} / {hi} / {thrifty}", "USD low / likely / high / thrifty version", EST, "low", quote)
    for name, eng, price, life, auto, fitting, prop in ideas.ENGINE_BUDGET:
        add("Cheaper engines", name, f"engine {price}; fitting out {fitting}; propeller {prop}; {life} h of life", "USD", "asking prices seen, own estimate", "low", quote)
    add("Cost of building", "contingency on top", cost.CONTINGENCY, "-", "practice", "medium", "quotes")
    return out


def write(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "assumptions.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "group", "assumption", "value", "unit", "basis", "confidence", "how to replace it"])
        for i, row in enumerate(rows(), 1):
            w.writerow([f"A-{i:03d}", *row])
