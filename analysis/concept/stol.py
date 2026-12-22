"""Four short-field aircraft, what makes them short, and the same recipes tried on X1."""
from __future__ import annotations

import math
from dataclasses import replace

from . import baseline as b
from .benchmarks import IO360_180, R912IS
from .core import G, KT, RHO0, Aircraft, Propeller, climb_rate, cruise, landing, stall_speed, takeoff, thrust
from .uncertainty import run as spread

# Masses, wings and claimed runs: docs/research/short-takeoff-aircraft.md. Drag areas and lift coefficients are own estimates.
# name: (aircraft, empty kg, claimed run m, what the claim says)
AIRCRAFT = {
    "Zenith CH 701": (Aircraft("Zenith CH 701", 499, 11.33, 8.23, 0.95, R912IS, Propeller(1.83, False, 0.97), 1.7, 2.3, 2.8, 0.72, 0.03, 0.07),
                      263, 37, "maker, full weight, grass"),
    "Zenith CH 750": (Aircraft("Zenith CH 750", 653, 13.38, 9.10, 1.00, R912IS, Propeller(1.83, False, 0.97), 1.7, 2.3, 2.8, 0.72, 0.03, 0.07),
                      352, 30, "press, with 120 hp, weight not stated"),
    "Carbon Cub SS": (Aircraft("Carbon Cub SS", 599, 16.6, 10.4, 0.75, IO360_180, Propeller(2.08, False, 0.97), 1.6, 2.0, 2.4, 0.76, 0.03, 0.08, tyre=(0.66, 0.25)),
                      None, 61, "press data sheet"),
    "Carbon Cub FX-3": (Aircraft("Carbon Cub FX-3", 907, 16.24, 10.4, 0.75, replace(IO360_180, p_to=139.0), Propeller(2.03, True, 0.97), 1.6, 2.0, 2.4, 0.76, 0.03, 0.08, tyre=(0.66, 0.25)),
                        464, 27, "demonstrated, weight not stated"),
}

LIFT_PER_DEG = lambda aspect: math.radians(1) * 2 * math.pi / (1 + 2 / aspect)


def compare() -> list[dict]:
    rows = []
    for name, (ac, empty, claim, note) in {**AIRCRAFT, "X1 (B1), full": (b.AIRCRAFT, b.EMPTY, None, "this plan"),
                                           "X1 (B1), one 90 kg pilot, 30 litres": (replace(b.AIRCRAFT, mtow=b.EMPTY + 90 + 22), b.EMPTY, None, "this plan")}.items():
        rows.append(dict(name=name, mass=ac.mtow, empty_share=empty / ac.mtow if empty else None, wing_load=ac.mtow / ac.s, kg_per_kw=ac.mtow / ac.engine.p_to,
                         pull_share=thrust(ac.engine.p_to * 1000 * ac.prop.power_fraction(0), 0.1, RHO0, ac.prop) / (ac.mtow * G),
                         stall_kt=stall_speed(ac, ac.cl_ld) / KT, run=takeoff(ac)["run"], claim=claim, note=note))
    return rows


def nose_angles() -> dict:
    """How far the nose can rise before the tail touches, and the lift that allows at lift-off."""
    wheel_x, rear_keel = b.WHEEL_DOWN[0], [(float(x), float(z)) for x, z in b.HULL[:, :2] if x > 4]
    land = min([math.degrees(math.atan2(z - b.GROUND_Z, x - wheel_x)) for x, z in rear_keel if x > 5] + [math.degrees(math.atan2(b.BOOM_END[1] - b.GROUND_Z, b.BOOM_END[0] - wheel_x))])
    x, z = rear_keel[-1]
    water = math.degrees(math.atan2(z, x - 3.45))
    lift = lambda deg: 0.9 + LIFT_PER_DEG(b.AIRCRAFT.ar) * (deg + 4)      # wing set at 4 degrees, 0.9 from camber and flap
    return dict(land_deg=land, water_deg=water, lift_land=lift(land - 2), lift_water=lift(water - 1),
                need_b1=b.AIRCRAFT.cl_to / 1.21, need_slats=2.30 / 1.21, need_zenith=2.8 / 1.21)


# recipe: (from, kg added, drag area added, lift coefficients at take-off and landing, propeller diameter, note)
RECIPES = {
    "B1 as it is": ("", 0, 0.0, None, None),
    "Small vortex fins on the wing": ("Carbon Cub", 1, 0.005, (1.90, 2.25), None),
    "Fixed slats along the whole wing": ("CH 701", 12, 0.150, (2.30, 2.65), None),
    "Slats that open by themselves": ("DRACO", 14, 0.035, (2.15, 2.50), None),
    "Bigger propeller, 1.90 m": ("DRACO", 2, 0.0, None, 1.90),
    "50 kg lighter": ("Carbon Cub", -50, 0.0, None, None),
    "Vortex fins, 1.90 m propeller": ("mix", 3, 0.005, (1.90, 2.25), 1.90),
    "Vortex fins, 1.90 m propeller, 50 kg lighter": ("mix", -47, 0.005, (1.90, 2.25), 1.90),
    "Opening slats, 1.90 m propeller, 50 kg lighter": ("mix", -34, 0.035, (2.15, 2.50), 1.90),
}


def recipe(kg, f, lift, prop_d) -> Aircraft:
    a = b.AIRCRAFT
    a = replace(a, f0=a.f0 + f)
    a = replace(a, cl_to=lift[0], cl_ld=lift[1]) if lift else a
    return replace(a, prop=replace(a.prop, diameter=prop_d)) if prop_d else a


def on_x1(n: int = 400) -> list[dict]:
    """Every recipe at the same 980 kg: kilograms saved become fuel, kilograms added take it away."""
    rows = []
    for name, (src, kg, f, lift, prop_d) in RECIPES.items():
        a, mc = recipe(kg, f, lift, prop_d), spread(n, aircraft=recipe(kg, f, lift, prop_d), heavier=1.08 * kg if kg > 0 else kg)
        light = replace(a, mtow=b.EMPTY + kg + 112)
        rows.append(dict(name=name, source=src, kg=kg, grass=mc["land_run"]["p50"], soft_sand=mc["soft_sand"]["p50"], water=mc["water_run"]["p50"], over_15m=mc["land_15m"]["p50"],
                         landing=landing(a)["obstacle"], range_nm=mc["range_nm"]["p50"], l_100km=mc["l_100km"]["p50"], climb=mc["climb"]["p50"], stall_kt=mc["stall_kt"]["p50"],
                         light_grass=takeoff(light)["run"], all_musts=mc["all_musts"]))
    return rows
