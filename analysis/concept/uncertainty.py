"""Monte Carlo spread of baseline performance from uncertain drag, mass, lift, thrust and fuel burn."""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from . import baseline as b
from .core import KT, climb_rate, cruise, speed_at_power, stall_speed, takeoff
from .sizing import Requirements

SPREAD = dict(drag=(0.85, 1.00, 1.20), empty=(0.95, 1.00, 1.12), lift=(0.92, 1.00, 1.05), prop=(0.94, 1.00, 1.04),
              sfc=(0.95, 1.00, 1.08), hump=(0.85, 1.00, 1.20), old_hull=(0.0, 0.2, 1.0), span_eff=(0.92, 1.00, 1.05),
              land_model=(0.90, 1.00, 1.12), ground=(0.80, 1.00, 1.40), water_model=(0.85, 1.00, 1.20), climb_model=(0.80, 0.90, 1.05))
# metric: (which way is better, must, goal). Reasons are in docs/archive/requirements-b1.md.
# Fuel was 14 / 12 for the sleeker B0; the owner has since put ruggedness before speed and fuel.
TARGETS = dict(stall_kt=("low", 45, 38), land_run=("low", 200, 150), dirt_run=("low", 200, 150), soft_sand=("low", 300, 250),
               land_15m=("low", 330, 280), water_run=("low", 300, 250), climb=("high", 3.0, 4.0), range_nm=("high", 300, 400),
               useful=("high", 280, 310), l_100km=("low", 15, 13))
# The *_model entries carry the scatter seen in validate.py: about +/-10 % on land runs and +/-15 % on water
# runs, and a climb rate that the model puts slightly too high.


def run(n: int = 1500, seed: int = 7, lighter: float = 0.0, payload: float = 220.0, prop_d: float | None = None,
        aircraft=None, heavier: float = 0.0, mtow: float | None = None, empty: float | None = None,
        tank_l: float | None = None, targets: dict | None = None, high: bool = False) -> dict:
    """lighter: kilograms taken out of the empty mass; prop_d: another propeller diameter (m); aircraft: a changed baseline."""
    rng = np.random.default_rng(seed)
    mtow, empty, tank_l, targets = mtow or b.MTOW, empty or b.EMPTY, tank_l or b.FUEL_CAPACITY_L, targets or TARGETS
    r, out = Requirements(), {}
    for _ in range(n):
        k = {name: rng.triangular(*t) for name, t in SPREAD.items()}
        a = aircraft or b.AIRCRAFT
        a = a if prop_d is None else replace(a, prop=replace(a.prop, diameter=prop_d))
        ac = replace(a, f0=a.f0 * k["drag"], cl_to=a.cl_to * k["lift"], cl_ld=a.cl_ld * k["lift"], e=a.e * k["span_eff"],
                     prop=replace(a.prop, install=a.prop.install * k["prop"]), hull=a.hull and replace(a.hull, hump_factor=a.hull.hump_factor * k["hump"], old=k["old_hull"]),
                     engine=replace(a.engine, bsfc=a.engine.bsfc * k["sfc"]))
        land = takeoff(ac)
        c = cruise(ac, r.v_cruise_kt * KT, r.h_cruise, 0.95 * mtow)
        useful = mtow - (empty - lighter + heavier) * k["empty"]
        fuel = min(tank_l, max(0.0, useful - payload) / a.engine.fuel_density)
        rng_nm = max(0.0, (fuel - 5) / c["lph"] - r.reserve_h) * r.v_cruise_kt
        row = dict(stall_kt=stall_speed(ac, ac.cl_ld) / KT, land_run=land["run"] * k["land_model"],
                   dirt_run=takeoff(ac, "rough dirt track", mu_factor=k["ground"])["run"] * k["land_model"],
                   soft_sand=takeoff(ac, "soft sand", mu_factor=k["ground"])["run"] * k["land_model"],
                   land_15m=land["obstacle"] * k["land_model"],
                   climb=climb_rate(ac, 0, mtow) * k["climb_model"], l_100km=c["l_100km"], lph=c["lph"],
                   useful=useful, range_nm=rng_nm, fast_kt=speed_at_power(ac, 0.75 * a.engine.p_mc, 2440, 0.95 * mtow) / KT)
        if ac.hull:
            row["water_run"] = takeoff(ac, "water")["run"] * k["water_model"]
        if high:                                         # mountain strip at 2,000 m, 20 degrees warmer than standard
            row["high_run"] = takeoff(ac, h=2000, d_temp=20)["run"] * k["land_model"]
            row["high_climb"] = climb_rate(ac, 2000, mtow, d_temp=20) * k["climb_model"]
        for key, v in row.items():
            out.setdefault(key, []).append(v)
    res, all_musts = {}, np.ones(n, bool)
    for key, v in out.items():
        v = np.array(v)
        res[key] = dict(zip(("p10", "p50", "p90"), map(float, np.percentile(v, (10, 50, 90)))))
        if key in targets:
            better, must, goal = targets[key]
            ok = [v <= x if better == "low" else v >= x for x in (must, goal)]
            res[key].update(must=must, goal=goal, chance_must=float(ok[0].mean()), chance_goal=float(ok[1].mean()))
            all_musts &= ok[0]
    res["all_musts"] = float(all_musts.mean())
    return res
