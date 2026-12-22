"""The founder's ideas, each measured on the same baseline aircraft B0.

Masses, thrusts and drag of the added equipment are assumptions, listed in docs/registers/assumptions.csv,
with precedents in docs/research/founder-ideas-precedents.md.
"""
from __future__ import annotations

import math
from dataclasses import replace

from . import baseline as b
from .core import (G, KT, Propeller, climb_rate, cruise, drag, speed_at_power, stall_speed, takeoff, thrust)
from .sizing import BY_KEY, Requirements, build, close, empty_mass, fuel_mass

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


# ------------------------------------------------------------------ short-burst take-off help
def _electric_props(kw_each, diameter, n=2):
    prop = Propeller(diameter, True, 0.90)
    return lambda v, t: n * thrust(kw_each * 1000, v, 1.225, prop) if t < 90 else 0.0


#        name, added kg, extra drag area m2, extra shaft kW, assist(v, t), changes to the aircraft, keeps flying without the engine?
AIDS = [
    ("Two small jets, 550 N each", 32, 0.010, 0, lambda v, t: 1100 * (1 - 0.004 * v), {}, "too weak to hold height"),
    ("Two solid rockets, 1100 N each, 15 s", 42, 0.010, 0, lambda v, t: 2200 if t < 15 else 0, {}, "for 15 seconds"),
    ("Nitrous oxide, +30 kW for 60 s", 14, 0.0, 30, None, {}, "no"),
    ("Electric motor on the main propeller, +40 kW", 38, 0.0, 40, None, {}, "yes, if shaft turns"),
    ("Two electric folding propellers, 20 kW each", 40, 0.006, 0, _electric_props(20, 1.2), {}, "yes, independent"),
    ("Slats on the wing", 14, 0.035, 0, None, dict(cl_to=2.30, cl_ld=2.65), "no"),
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
def batteries(pack_kwh_per_kg=0.17, usable=0.85) -> dict:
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
    return dict(cruise_kw=kw, trip_kwh=trip_kwh, trip_battery_kg=trip_kwh / usable / pack_kwh_per_kg,
                trip_petrol_kg=kw * sfc * (300 / 90 + 0.75), petrol_shaft_kwh_per_kg=1 / sfc, pack_kwh_per_kg=pack_kwh_per_kg,
                level_flight_kw=need, level_speed_kt=sink[1] / KT, glide_ratio=glide,
                emergency={kwh: dict(pack_kg=kwh / pack_kwh_per_kg, minutes=60 * kwh * usable / need,
                                     km=kwh * usable / need * sink[1] * 3.6) for kwh in (1.5, 2.5, 4.0, 6.0)},
                road_ev_pack=dict(kwh=75, kg=480, nm=75 * usable / elec * 90, useful_load_kg=b.MTOW - b.EMPTY))


# ------------------------------------------------------------------ skis and floats
def equipment_archs() -> list[tuple]:
    """Hull layout with each idea built in, ready to be re-sized for the same mission."""
    a = HULL_ARCH
    add = lambda kg, f: replace(a, extra_m=a.extra_m + kg, extra_f=a.extra_f + f)
    return [("Wings with struts and fabric, instead of clean metal", replace(a, wing_density=5.6, wing_cd=0.0092, strut_f=0.040)),
            ("Sliding shoe under the hull", add(8, 0.0)), ("Retractable wide skis beside the wheels", add(42, 0.025)),
            ("Side floats that retract, instead of fixed ones", add(20, -0.030)),
            ("Two electric boosters and their battery", add(AIDS[4][1], AIDS[4][2])),
            ("Full hybrid: generator, battery, four propellers", BY_KEY["H"])]


def snow() -> dict:
    """How far the hull sinks before the snow carries it, against wheels and add-on skis."""
    tan20, weight = math.tan(math.radians(20)), b.MTOW * G
    sink = {}
    for kpa in (3, 5, 10):                                        # bearing strength of soft, settled, firm snow
        area = weight / (kpa * 1000)
        half = area / 2.4 / 2                                     # 2.4 m of hull carries load
        sink[kpa] = dict(area_m2=area, depth_cm=100 * min(half, 0.6) * tan20, enough=half <= 0.6)
    return dict(hull_sink=sink, hull_area_m2=2.4 * 1.2, tyre_kpa=140, ski_area_m2=1.0, ski_kpa=weight / 1.0 / 1000,
                run={k: takeoff(b.AIRCRAFT, k)["run"] for k in ("dry snow on hull", "wet snow on hull", "soft sand", "firm sand")})


def kilo_prices() -> dict:
    """What one more kilogram costs, in take-off mass and in range."""
    r = Requirements()
    ref, more = close(HULL_ARCH, r), close(HULL_ARCH, replace(r, payload=r.payload + 20))
    lph = cruise(b.AIRCRAFT, 90 * KT, r.h_cruise, 0.95 * b.MTOW)["lph"]
    return dict(mtow_per_payload_kg=(more["mtow"] - ref["mtow"]) / 20, nm_per_kg=90 / (lph * b.AIRCRAFT.engine.fuel_density))
