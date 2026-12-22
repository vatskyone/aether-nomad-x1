"""The founder's ideas, each measured on the same baseline aircraft B1.

Masses, thrusts and drag of the added equipment are assumptions, listed in docs/registers/assumptions.csv,
with precedents in docs/research/founder-ideas-precedents.md.
"""
from __future__ import annotations

import math
from dataclasses import replace

from . import baseline as b
from .core import (G, KT, Propeller, climb_rate, cruise, drag, speed_at_power, stall_speed, takeoff, thrust)
from .benchmarks import AM15T, IO360_180, R916IS, UL520I
from .sizing import BY_KEY, Requirements, build, close, drag_area, empty_mass, fuel_mass

HULL_ARCH = BY_KEY["C"]


# ------------------------------------------------------------------ real engines
def with_engine(eng, r: Requirements, boosters: bool = False, growth: float = 1.08) -> dict:
    """Size the hull layout around an engine that exists. Mass and wing are solved; field lengths follow.

    boosters adds the two electric folding propellers and their battery, used for take-off only."""
    kg, f, assist = (AIDS[4][1], AIDS[4][2], AIDS[4][4]) if boosters else (0, 0, None)
    a, m = replace(HULL_ARCH, extra_m=HULL_ARCH.extra_m + kg, extra_f=HULL_ARCH.extra_f + f), 800.0
    for _ in range(80):
        ac = build(a, r, m, eng.p_to, engine=eng)
        fuel = fuel_mass(ac, r, m)
        empty = growth * sum(empty_mass(a, ac.s, m, eng.p_to, r.seats, fuel / eng.fuel_density, eng.m_inst).values())
        new = empty + r.payload + fuel
        if abs(new - m) < 0.2:
            break
        m += 0.7 * (new - m)
    hot = dict(h=1500, d_temp=20, assist=assist)
    return dict(engine=eng.name, boosters=boosters, p_to=eng.p_to, p_mc=eng.p_mc, mtow=m, empty=empty, fuel_kg=fuel, wing=ac.s,
                grass=takeoff(ac, assist=assist)["run"], water=takeoff(ac, "water", assist=assist)["run"], grass_hot=takeoff(ac, **hot)["run"],
                water_hot=takeoff(ac, "water", **hot)["run"], climb=climb_rate(ac, 0, m),
                fast_kt=speed_at_power(ac, 0.75 * eng.p_mc, 2440, 0.95 * m) / KT, price=eng.price, tbo=eng.tbo_h,
                kg_per_kw=eng.m_inst / eng.p_to, **cruise(ac, r.v_cruise_kt * KT, r.h_cruise, 0.95 * m))


#      name, engine, price of the engine as bought, hours of life left, automatic propeller?, fitting out, propeller price
ENGINE_BUDGET = [
    ("New Rotax 916 iS, automatic propeller", R916IS, 57000, 2000, True, 8000, 12000),
    ("New UL Power 520i, hand-set propeller", UL520I, 35000, 2000, False, 8000, 4500),
    ("Used Lycoming O-360, used automatic propeller", IO360_180, 22000, 1000, True, 8000, 8000),
    ("Used Lycoming O-360, hand-set propeller", IO360_180, 22000, 1000, False, 8000, 4500),
    ("New converted car engine, hand-set propeller", AM15T, 17000, 1500, False, 8000, 4500),
]


def engine_budget() -> list[dict]:
    """The same finished airframe B1 with cheaper engines: two people, bags and fuel for 300 nm."""
    r, out = replace(Requirements(), range_nm=300), []
    for name, eng, price, life, auto, fitting, prop_price in ENGINE_BUDGET:
        parts = empty_mass(b.ARCH, b.S, b.DESIGN_MASS, eng.p_to, 2, b.FUEL_CAPACITY_L, eng.m_inst)
        parts["propeller"] -= 0 if auto else 6
        empty, m = b.GROWTH * sum(parts.values()), 900.0
        for _ in range(30):
            ac = replace(b.AIRCRAFT, mtow=m, f0=sum(drag_area(b.ARCH, b.S, m).values()), engine=eng, prop=replace(b.AIRCRAFT.prop, constant_speed=auto))
            fuel = fuel_mass(ac, r, m)
            m = empty + r.payload + fuel
        lph = cruise(ac, r.v_cruise_kt * KT, r.h_cruise, 0.95 * m)
        out.append(dict(name=name, cost=price + fitting + prop_price, saves=ENGINE_BUDGET[0][2] + ENGINE_BUDGET[0][5] + ENGINE_BUDGET[0][6] - price - fitting - prop_price,
                        mass=m, empty=empty, fuel_l=fuel / eng.fuel_density, lph=lph["lph"], l_100km=lph["l_100km"], climb=climb_rate(ac, 0, m),
                        grass=takeoff(ac)["run"], soft_sand=takeoff(ac, "soft sand")["run"], water=takeoff(ac, "water")["run"],
                        water_hot=takeoff(ac, "water", h=1500, d_temp=20)["run"], stall_kt=stall_speed(ac, ac.cl_ld) / KT,
                        engine_per_hour=(price + fitting) / life, fuel_per_hour=1.50 * lph["lph"]))
    return out


# ------------------------------------------------------------------ short-burst take-off help
def _electric_props(kw_each, diameter, n=2):
    prop = Propeller(diameter, True, 0.90)
    return lambda v, t: n * thrust(kw_each * 1000, v, 1.225, prop) if t < 90 else 0.0


# Electric aids: about 43 kW from the battery at 0.6 kW per kilogram of pack (glider packs give 0.5 to 0.7), so 70 kg of battery.
#        name, added kg, extra drag area m2, extra shaft kW, assist(v, t), changes to the aircraft, keeps flying without the engine?
AIDS = [
    ("Two small jets, 550 N each", 32, 0.010, 0, lambda v, t: 1100 * (1 - 0.004 * v), {}, "too weak to hold height"),
    ("Two solid rockets, 1100 N each, 12 s", 47, 0.010, 0, lambda v, t: 2200 if t < 12 else 0, {}, "for 12 seconds"),
    ("Nitrous oxide, +30 kW for 60 s", 14, 0.0, 30, None, {}, "no"),
    ("Electric motor on the main propeller, +40 kW", 95, 0.0, 40, None, {}, "yes, if shaft turns"),
    ("Two electric folding propellers, 20 kW each", 100, 0.006, 0, _electric_props(20, 1.2), {}, "yes, independent"),
    ("Slats that open by themselves", 14, 0.035, 0, None, dict(cl_to=2.30, cl_ld=2.65), "no"),
    ("Bigger main propeller, 2.05 m", 3, 0.0, 0, None, dict(diameter=2.05), "no"),
]


def takeoff_aids() -> list[dict]:
    """Runs with the aid's own mass on board, against the plain aircraft, a headwind and a lighter load."""
    base, rows = b.AIRCRAFT, []

    def row(name, ac, m, assist=None, added=0.0, note="", headwind=0.0, dkw=0.0):
        run = lambda *a, **k: takeoff(ac, *a, m=m, assist=assist, headwind=headwind, **k)["run"]
        rows.append(dict(name=name, added_kg=added, grass=run("short grass"), water=run("water"), soft_sand=run("soft sand"),
                         water_hot=run("water", h=1500, d_temp=20), emergency=note))

    row("Aircraft as it is", base, b.MTOW)
    for name, kg, f, kw, assist, change, note in AIDS:
        ac = replace(base, f0=base.f0 + f, engine=replace(base.engine, p_to=base.engine.p_to + kw),
                     cl_to=change.get("cl_to", base.cl_to), cl_ld=change.get("cl_ld", base.cl_ld),
                     prop=replace(base.prop, diameter=change.get("diameter", base.prop.diameter)))
        row(name, ac, b.MTOW + kg, assist, kg, note)
    row("10 kt headwind", base, b.MTOW, headwind=10 * KT)
    row("100 kg less on board", base, b.MTOW - 100, added=-100)
    return rows


# ------------------------------------------------------------------ batteries
def batteries(pack_kwh_per_kg=0.17, usable=0.85, burst_kw_per_kg=(0.5, 0.74)) -> dict:
    """What a lithium-ion pack can and cannot do for this aircraft."""
    ac, r = b.AIRCRAFT, Requirements()
    kw = cruise(ac, 90 * KT, r.h_cruise, 0.95 * b.MTOW)["p_kw"]
    elec = kw / 0.92                                              # motor and controller losses
    trip_kwh = elec * (300 / 90 + 0.75)
    sfc = cruise(ac, 90 * KT, r.h_cruise, 0.95 * b.MTOW)["lph"] * ac.engine.fuel_density / kw
    v_min = 1.2 * stall_speed(ac, ac.cl_clean)
    vs = [v_min + 0.5 * k for k in range(40)]                     # never slower than 1.2 x stall
    dead = 0.06                                                   # stopped main propeller, m2
    sink = min((drag(ac, v, 1.19, b.MTOW, dead) * v, v) for v in vs)
    need = sink[0] / 1000 / 0.68 / 0.92                           # small propellers, motor losses
    glide = max(b.MTOW * G / drag(ac, v, 1.19, b.MTOW, dead) for v in vs)
    packs = [need / p for p in burst_kw_per_kg[::-1]]             # mass set by burst power, not by energy
    return dict(cruise_kw=kw, trip_kwh=trip_kwh, trip_battery_kg=trip_kwh / usable / pack_kwh_per_kg,
                trip_petrol_kg=kw * sfc * (300 / 90 + 0.75), petrol_shaft_kwh_per_kg=1 / sfc, pack_kwh_per_kg=pack_kwh_per_kg,
                level_flight_kw=need, level_speed_kt=sink[1] / KT, glide_ratio=glide,
                emergency=[dict(pack_kg=kg, kwh=kg * pack_kwh_per_kg, minutes=60 * kg * pack_kwh_per_kg * usable / need,
                                km=kg * pack_kwh_per_kg * usable / need * sink[1] * 3.6) for kg in packs],
                road_ev_pack=dict(kwh=75, kg=480, nm=75 * usable / elec * 90, useful_load_kg=b.MTOW - b.EMPTY))


# ------------------------------------------------------------------ skis, floats, wheels and wings
def equipment_archs() -> list[tuple]:
    """Hull layout with each idea built in, ready to be re-sized for the same mission."""
    a = HULL_ARCH
    add = lambda kg, f, **k: replace(a, extra_m=a.extra_m + kg, extra_f=a.extra_f + f, **k)
    return [("Small wheels instead of big ones", add(-30, -0.030, tyre=(0.50, 0.20), f_gear_down=0.06)),
            ("Even bigger wheels, 31 inch", add(14, 0.030, tyre=(0.79, 0.33), f_gear_down=0.15)),
            ("Clean metal wings without struts", replace(a, wing_density=7.0, wing_cd=0.0085, strut_f=0.0)),
            ("Wings of Super Cub size, 10.8 m span", replace(a, aspect=7.0)),
            ("Sliding shoe under the hull", add(8, 0.0)), ("Side floats that lower to become skis", add(30, 0.005)),
            ("Separate retractable skis beside the wheels", add(50, 0.030)),
            ("Side floats that fold away in flight", add(20, -0.030)),
            ("Two electric boosters and their battery", add(AIDS[4][1], AIDS[4][2])),
            ("Full hybrid: generator, battery, four propellers", BY_KEY["H"])]


def kilo_prices() -> dict:
    """What one more kilogram costs, in take-off mass and in range."""
    r = Requirements()
    ref, more = close(HULL_ARCH, r), close(HULL_ARCH, replace(r, payload=r.payload + 20))
    lph = cruise(b.AIRCRAFT, 90 * KT, r.h_cruise, 0.95 * b.MTOW)["lph"]
    return dict(mtow_per_payload_kg=(more["mtow"] - ref["mtow"]) / 20, nm_per_kg=90 / (lph * b.AIRCRAFT.engine.fuel_density))
