"""Regenerate every number and figure used in the plan: python3 run_all.py (about a minute)."""
import json
from concurrent.futures import ProcessPoolExecutor
import math
from dataclasses import replace
from pathlib import Path

import validate
from concept import baseline as b
from concept import assumptions, cost, figures, ideas, propeller, wheels, workshop
from concept.benchmarks import ENGINE_CHOICE
from concept.core import (KT, MU, RHO0, climb_rate, cruise, landing, speed_at_power, stall_speed, takeoff, thrust)
from concept.sizing import BY_KEY, CANDIDATES, Requirements, close, drag_area
from concept.trade import CRITERIA, DIY_WEIGHTS, JUDGEMENT, OWNER_WEIGHTS, WEIGHTS, ranking_robustness, score_table
from concept import b3, b3plus, b3x, land, light, stol, tough
from concept.uncertainty import run as monte_carlo

OUT = Path(__file__).parent / "results"
FIG = Path(__file__).parents[1] / "docs" / "figures"
REG = Path(__file__).parents[1] / "docs" / "registers"
GUIDES = Path(__file__).parents[1] / "docs" / "guides"
SIM = Path(__file__).parents[1] / "simulator" / "versions.js"


def write_simulator(study):
    """The aircraft versions for the flight simulator, straight from the model."""
    data = json.dumps(dict(versions=study["versions"], refs=study["refs"]), indent=1, default=float)
    SIM.write_text("/* Written by analysis/run_all.py. Do not edit. */\n(typeof window !== 'undefined' ? window : globalThis).X1Versions = " + data
                   + ";\nif (typeof module !== 'undefined') module.exports = globalThis.X1Versions || window.X1Versions;\n")


def brief(x):
    return dict(mtow=x["mtow"], empty=x["empty"], fuel_kg=x["fuel"], wing=x["ac"].s, power=x["power"], f0=x["f0"],
                lph=x["lph"], l_100km=x["l_100km"], land_run=x["land"]["run"], land_15m=x["land"]["obstacle"],
                water_run=x["water"]["run"] if x["water"] else None, climb=x["climb"])


def trade_and_wishes(res, req, hull):
    sized = {a.key: close(a, req) for a in CANDIDATES}
    res["candidates"] = {k: dict(label=v["arch"].label, **brief(v)) for k, v in sized.items()}
    for name, diy, w in (("owner_rugged", True, OWNER_WEIGHTS), ("first_time_builder", True, DIY_WEIGHTS), ("dossier_weights", False, WEIGHTS)):
        s = score_table(sized, diy)
        share = ranking_robustness(s, w)
        res.setdefault("trade", {})[name] = {
            k: dict(zip(CRITERIA, map(float, v)), total=float(v @ w), first_place_share=float(share[k]), reason=JUDGEMENT[k][4])
            for k, v in s.items()}
    changes = [("4 seats and 380 kg payload", dict(seats=4, payload=380)), ("40 kg more people and bags", dict(payload=req.payload + 40)),
               ("40 kg less people and bags", dict(payload=req.payload - 40)), ("Stall at 34 kt instead of 38", dict(vs0_kt=34)),
               ("Stall at 42 kt instead of 38", dict(vs0_kt=42)), ("Range 550 nm instead of 400", dict(range_nm=550)),
               ("Range 300 nm instead of 400", dict(range_nm=300)), ("Grass run of 100 m instead of 150", dict(land_run=100)),
               ("Water run of 150 m instead of 250", dict(water_run=150))]
    res["reference"] = brief(sized["C"])
    res["wish_price"] = [dict(change=t, **brief(close(hull, replace(req, **kw)))) for t, kw in changes]
    res["wish_price"] += [dict(change=t, **brief(close(a, req))) for t, a in ideas.equipment_archs()]
    res["hull_drag_minus_20pct"] = brief(close(replace(hull, body_f=0.8 * hull.body_f), req))
    res["stall_sweep"] = [dict(vs0=v, **brief(close(hull, replace(req, vs0_kt=v)))) for v in range(32, 49)]


def baseline_checks(res, req):
    ac, m = b.AIRCRAFT, b.MTOW
    loads = {}
    for name, load in b.LOADINGS.items():
        mm, x, z = b.centre_of_mass(*load)
        d, t = b.float_level(mm, x)
        loads[name] = dict(mass=mm, cg_pct=100 * (x - b.WING_LE) / b.CHORD, cg_z=z, static_margin_pct=100 * b.static_margin(x),
                           draft=d, trim_deg=math.degrees(t), step_angle=math.degrees(math.atan((b.STEP_X - x) / z)),
                           tip_back_deg=math.degrees(math.atan((b.MAIN_X - x) / (z - b.GROUND_Z))),
                           prop_clearance=b.PROP_Z - b.PROP_D / 2 - (d + (b.PROP_X - 3.2) * math.tan(t)))
    mm, x, z = b.centre_of_mass()
    ice = dict(brakes_only=landing(ac, mu_brake=0.06)["run"], with_reverse=landing(ac, mu_brake=0.06, reverse_n=1200)["run"])
    res["baseline"] = dict(
        mtow=m, empty=b.EMPTY, useful=m - b.EMPTY, fuel_after_payload_l=(m - b.EMPTY - req.payload) / ac.engine.fuel_density,
        mass_parts={k: v * b.GROWTH for k, v in b.PARTS.items()}, drag_parts=drag_area(b.ARCH, b.S, m), f0=ac.f0,
        stall_kt=stall_speed(ac, ac.cl_ld) / KT, stall_clean_kt=stall_speed(ac, ac.cl_clean) / KT,
        takeoff={s: takeoff(ac, s) for s in [*MU, "water"]},
        takeoff_hot_high={s: takeoff(ac, s, h=1500, d_temp=20) for s in ("short grass", "water")},
        landing_grass=landing(ac), landing_water=landing(ac, "water"), landing_ice=ice, climb=climb_rate(ac, 0, m),
        climb_takeoff_power=climb_rate(ac, 0, m, takeoff_power=True),
        cruise={v: cruise(ac, v * KT, req.h_cruise, 0.95 * m) for v in (80, 90, 100, 110)},
        speed_75pct_kt=speed_at_power(ac, 0.75 * ac.engine.p_mc, req.h_cruise, 0.95 * m) / KT, loadings=loads,
        neutral_point_pct=100 * b.neutral_point(), pitch=b.pitch_checks(x, z),
        spare_buoyancy_pct=100 * (b.immersed(1.5)[0] * 1000 / m - 1),
        righting_arm_mm={h: 1000 * b.righting_arm(mm, x, z, h) for h in (2, 5, 8, 10, 15, 20)},
        righting_arm_no_sponsons_mm={h: 1000 * b.righting_arm(mm, x, z, h, False) for h in (2, 5, 8)})
    res["flooding"] = b.flood_cases()
    res["water_inside"] = [b.trapped_water(w, n) for n in ("solo 60 kg, reserve fuel", "two people, bags, full fuel") for w in (20, 40, 60)]
    res["cabin"] = b.cabin_space()


def money(res):
    lph = res["baseline"]["cruise"][90]["lph"]
    full = cost.Ownership("Fully insured, paid work", 220000, lph)
    cheap = next(e for e in res["ideas"]["engine_budget"] if e["name"].startswith("Used Lycoming O-360, used auto"))
    thrifty = replace(cost.diy_owner(cheap["lph"]), name="Self-built, thrifty version", engine_price=30000, tbo_h=1000)
    owners = [replace(cost.diy_owner(lph), name="Self-built"), thrifty,
              replace(thrifty, name="Self-built, thrifty, aviation fuel", fuel_price=2.2), full, replace(full, name="Fully insured, hangar, aviation fuel", fuel_price=2.2, storage=5400),
              cost.Ownership("Kit aircraft on bought floats, self-built", 0, 34, 2.2, 60000, insurance_rate=0.0, liability=1800, inspection=600, airframe_h=12.0)]
    res["cost"] = [dict(case=o.name, hours=h, total=o.total(h), **o.per_hour(h)) for o in owners for h in (50, 100, 200)]
    res["build_cost"] = cost.build_cost()


def main():
    req, hull = Requirements(), BY_KEY["C"]
    res = {"validation": [dict(zip(("aircraft", "metric", "low", "high", "model", "error"), r)) for r in validate.rows()]}
    trade_and_wishes(res, req, hull)
    baseline_checks(res, req)
    levers = {"as it is": {}, "30 kg lighter": dict(lighter=30), "50 kg lighter": dict(lighter=50), "70 kg lighter": dict(lighter=70), "propeller of 1.90 m": dict(prop_d=1.90),
              "50 kg lighter and that propeller": dict(lighter=50, prop_d=1.90), "70 kg lighter and that propeller": dict(lighter=70, prop_d=1.90)}
    with ProcessPoolExecutor() as pool:                       # the random studies do not depend on each other
        middle, recipes = pool.submit(monte_carlo), pool.submit(stol.on_x1)
        changed = {name: pool.submit(monte_carlo, 400, **change) for name, change in levers.items()}
        res["land"] = land.study(pool)
        res["b3"] = b3.study(pool)
        res["b3x"] = b3x.study(pool)
        res["b3plus"] = b3plus.study(pool)
        res["tough"] = tough.study(pool)
        res["light"] = light.study()
        res["uncertainty"] = middle.result()
        res["levers"] = {name: f.result()["all_musts"] for name, f in changed.items()}
        res["stol"] = dict(compare=stol.compare(), nose=stol.nose_angles(), on_x1=recipes.result())
    must = replace(req, range_nm=300)
    res["ideas"] = dict(engines=[ideas.with_engine(e, must) for e in ENGINE_CHOICE],
                        engines_with_boosters=[ideas.with_engine(e, must, boosters=True) for e in ENGINE_CHOICE],
                        takeoff_aids=ideas.takeoff_aids(), batteries=ideas.batteries(), snow=wheels.snow_support(), kilo=ideas.kilo_prices(),
                        wheels=wheels.comparison(), engine_budget=ideas.engine_budget(),
                        propeller=propeller.study())
    money(res)
    res["workshop"] = dict(cabin=workshop.cabin_frames(), tenth_scale=workshop.model_targets(10.0), quarter_scale=workshop.model_targets(4.0),
                           panel=workshop.panel_test(), pulls=workshop.pull_tests())
    OUT.mkdir(exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    figures.write_all(res, FIG)
    three = [res[k] for k in ("b3", "b3plus", "b3x")]
    write_simulator(dict(versions=[v for r in three for v in r["versions"]], refs={k: v for r in three for k, v in r["refs"].items()}))
    assumptions.write(REG)
    workshop.write(GUIDES)
    return res


if __name__ == "__main__":
    main()
    print("wrote", OUT / "results.json", "and", FIG)
