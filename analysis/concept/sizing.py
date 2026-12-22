"""Empty-mass build-up and constraint-closed sizing of candidate architectures.

Every candidate is sized to the *same* mission and field limits, so differences in mass, power and
fuel are caused by the architecture and not by a different starting size.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .core import (KT, Aircraft, Engine, G, Hull, Propeller, RHO0, climb_rate, cruise, hump, landing,
                   stall_speed, takeoff, thrust)


@dataclass(frozen=True)
class Requirements:
    seats: int = 2
    payload: float = 220.0      # kg: two people of 90 kg and 40 kg of bags
    range_nm: float = 400.0     # still air, full payload, at economy cruise
    reserve_h: float = 0.75
    v_cruise_kt: float = 90.0   # economy cruise, TAS at h_cruise
    h_cruise: float = 2440.0    # m (8000 ft)
    vs0_kt: float = 38.0        # power off, MTOW, sea level
    land_run: float = 150.0     # m, short grass, sea level ISA
    water_run: float = 250.0    # m, calm fresh water
    climb: float = 4.0          # m/s at sea level, continuous power


@dataclass(frozen=True)
class Arch:
    key: str
    label: str
    water: bool
    body_f: float               # m2 at 800 kg: body, nacelle, their interference
    body_m: float               # kg at 800 kg: fuselage or hull structure
    wing_cd: float = 0.0085
    strut_f: float = 0.0
    extra_f: float = 0.0        # m2: fixed gear, floats, sponsons, foils
    extra_m: float = 0.0        # kg: items particular to this layout
    extra_m_frac: float = 0.0   # the same, as a fraction of MTOW
    gear_frac: float = 0.058
    wing_density: float = 7.0   # kg/m2 at 800 kg and aspect ratio 8.5
    f_gear_down: float = 0.06
    prop_install: float = 0.92
    prop_d: float = 1.83
    h_thrust: float = 0.70
    cl_to: float = 1.80         # inside the range of the five aircraft in benchmarks.py (1.65-1.85 and 1.95-2.17)
    cl_ld: float = 2.15
    hump_factor: float = 1.0
    sfc_factor: float = 1.0
    power_tax: float = 0.0      # kW taken from the propeller during takeoff
    n_props: int = 1
    aspect: float = 8.5
    tyre: tuple = (0.50, 0.20)  # main tyre: diameter, width, m


def drag_area(a: Arch, s: float, m: float) -> dict:
    k = (m / 800.0) ** (2 / 3)
    return dict(wing=0.93 * s * a.wing_cd, struts=a.strut_f, tail=0.32 * s * 0.0085, body=a.body_f * k,
                cooling=0.042 * k, gear_floats_sponsons=a.extra_f * k)


def empty_mass(a: Arch, s: float, m: float, p_kw: float, seats: int, fuel_l: float,
               engine_m: float | None = None) -> dict:
    ar = a.aspect
    return dict(
        wing=a.wing_density * s * (ar / 8.5) ** 0.6 * (m / 800) ** 0.35,
        tail=4.2 * 0.32 * s,
        body=a.body_m * (m / 800) ** 0.9 * (1 + 0.12 * (seats - 2)),
        gear=a.gear_frac * m,
        propulsion=engine_m if engine_m is not None else 47 + 0.65 * p_kw,
        propeller=15.0 * a.n_props,
        fuel_system=3 + 0.05 * fuel_l,
        controls=0.017 * m,
        electrical_avionics=24.0,
        cabin=21.0 * seats,
        parachute=0.027 * m + 5.0,  # Stratos Magnum 901 with straps: about 26 kg for 950 kg; mount and attachments 5 kg
        finish_and_marine=14.0 if a.water else 9.0,
        layout_specific=a.extra_m + a.extra_m_frac * m,
    )


def rubber_engine(p_kw: float, sfc_factor: float = 1.0) -> Engine:
    """A notional turbocharged Rotax-class engine scaled to the power the mission needs."""
    return Engine("scaled", p_kw, 0.88 * p_kw, 0.272 * sfc_factor, 47 + 0.65 * p_kw, 4570)


def build(a: Arch, r: Requirements, m: float, p_kw: float, engine: Engine | None = None,
          s: float | None = None) -> Aircraft:
    s = s or m * G / (0.5 * RHO0 * (r.vs0_kt * KT) ** 2 * a.cl_ld)
    hull = Hull(1.12 * (m / 750) ** (1 / 3), 20, a.hump_factor) if a.water else None
    d = a.prop_d * math.sqrt(a.n_props)  # equivalent disk for several propellers
    eng = engine or rubber_engine(p_kw - a.power_tax, a.sfc_factor)
    return Aircraft(a.label, m, s, math.sqrt(a.aspect * s), sum(drag_area(a, s, m).values()), eng,
                    Propeller(d, True, a.prop_install), 1.55, a.cl_to, a.cl_ld, 0.80, 0.025, 0.070,
                    a.f_gear_down, a.h_thrust, 4.6, hull, a.tyre)


def fuel_mass(ac: Aircraft, r: Requirements, m: float) -> float:
    c = cruise(ac, r.v_cruise_kt * KT, r.h_cruise, 0.95 * m)
    hours = r.range_nm / r.v_cruise_kt + r.reserve_h
    climb = 0.10 * ac.engine.p_mc * ac.engine.sfc(ac.engine.p_mc)  # six minutes at climb power
    return c["lph"] * ac.engine.fuel_density * hours + climb


def meets_field(ac: Aircraft, r: Requirements, m: float) -> bool:
    if climb_rate(ac, 0, m) < r.climb or takeoff(ac, "short grass", m)["run"] > r.land_run:
        return False
    if ac.hull:
        w = takeoff(ac, "water", m)
        if w["run"] > r.water_run or w["margin"] < 1.25:
            return False
    return True


def close(a: Arch, r: Requirements, growth: float = 1.08) -> dict:
    """Iterate mass, wing and power until the aircraft meets every requirement. growth = empty-mass margin."""
    m, p = 850.0 if r.seats == 2 else 1300.0, 110.0
    for _ in range(40):
        lo, hi = 45.0, 330.0
        for _ in range(16):
            mid = 0.5 * (lo + hi)
            if meets_field(build(a, r, m, mid), r, m):
                hi = mid
            else:
                lo = mid
        p = hi
        ac = build(a, r, m, p)
        fuel = fuel_mass(ac, r, m)
        parts = empty_mass(a, ac.s, m, p, r.seats, fuel / ac.engine.fuel_density)
        new = sum(parts.values()) * growth + r.payload + fuel
        if abs(new - m) < 0.5:
            break
        m += 0.7 * (new - m)
        if m > 6000:
            return dict(arch=a, closed=False)
    c = cruise(ac, r.v_cruise_kt * KT, r.h_cruise, 0.95 * m)
    return dict(arch=a, closed=True, ac=ac, mtow=m, empty=sum(parts.values()) * growth, fuel=fuel, power=p,
                parts=parts, f0=ac.f0, land=takeoff(ac, "short grass"), water=takeoff(ac, "water") if a.water else None,
                ldg=landing(ac, "short grass"), climb=climb_rate(ac, 0, m), **c)


# --------------------------------------------------------------------------- candidates
# Body drag is back-calculated from aircraft that exist, not from a clean-sheet build-up, which would
# be about 30 % too optimistic for hulls:
#   landplanes A, B : Cessna 172 (0.13 m2 at 800 kg) and Aviat Husky (0.17) -> 0.150
#   pusher hulls C  : Seamax M-22 (0.31) and ICON A5 (0.36)                -> 0.330
#   pylon hulls D   : Lake LA-4 (0.31) and SeaRey (0.41)                   -> 0.350
# E-I have no well-documented flying example; their values are estimates and are scored as such.
# Hull layouts with a normal wing share the same rugged equipment: 26-inch soft tyres on long-travel trailing arms that fold
# into wheel arches in the side floats (WHEELS_KG and WHEELS_F on top of small wheels), and a strut-braced, fabric-covered
# wing of the Piper Cub kind. Flight tests of tyres in the open show about +0.03 m2 for 25.5-inch and +0.06 m2 for 31-inch;
# the same is assumed for the wheel arches.
# Every hull also carries DRY_KG: foam blocks in bow, side floats and tail, seals and water sensors 15 kg, sliding shoe 8 kg.
WHEELS_KG, WHEELS_F, DRY_KG = 30.0, 0.030, 23.0
RUGGED = dict(tyre=(0.66, 0.25), f_gear_down=0.11, wing_density=5.6, wing_cd=0.0092, strut_f=0.040)
CANDIDATES = [
    Arch("A", "Tundra-tyre landplane (dossier render)", False, 0.150, 62, 0.0095, 0.040, 0.200, wing_density=6.2, tyre=(0.79, 0.33),
         gear_frac=0.060, f_gear_down=0.0, prop_install=0.97, prop_d=2.0, h_thrust=0.10),
    Arch("B", "The same landplane on amphibious floats", True, 0.150, 62, 0.0095, 0.040, 0.230, extra_m_frac=0.165,
         wing_density=6.2, gear_frac=0.0, f_gear_down=0.02, prop_install=0.97, prop_d=2.0, h_thrust=0.35,
         hump_factor=1.05, tyre=(0.44, 0.16)),
    Arch("C", "Hull, pusher behind cabin, side floats", True, 0.330, 80, extra_f=0.045 + WHEELS_F, extra_m=14 + WHEELS_KG + DRY_KG,
         prop_d=1.78, **RUGGED),
    Arch("D", "Hull, tractor engine on pylon", True, 0.350, 80, extra_f=0.045 + WHEELS_F, extra_m=24 + WHEELS_KG + DRY_KG,
         prop_install=0.96, h_thrust=1.40, cl_to=1.90, **RUGGED),
    Arch("E", "Hull, tail propeller on long shaft", True, 0.270, 84, extra_f=0.045 + WHEELS_F, extra_m=44 + WHEELS_KG + DRY_KG,
         prop_install=0.94, prop_d=1.70, h_thrust=0.45, **RUGGED),
    Arch("F", "Slim hull with hydrofoils and wheel-skis", True, 0.240, 76, extra_f=0.075, extra_m=36 + DRY_KG,
         prop_install=0.94, prop_d=1.70, h_thrust=0.60, hump_factor=1.05),
    Arch("G", "Air-cushion landing gear", True, 0.190, 74, extra_f=0.070, extra_m=62 + DRY_KG, gear_frac=0.012,
         prop_install=0.95, h_thrust=0.35, hump_factor=0.60, power_tax=32),
    Arch("H", "Hull, hybrid-electric blown wing", True, 0.270, 82, extra_f=0.075, extra_m=175 + DRY_KG, prop_install=0.92,
         prop_d=1.15, n_props=4, h_thrust=0.35, cl_to=3.2, cl_ld=3.6, sfc_factor=1.12),
    Arch("I", "Hull, twin engine", True, 0.350, 86, extra_f=0.045 + WHEELS_F, extra_m=62 + WHEELS_KG + DRY_KG, prop_install=0.93,
         prop_d=1.70, n_props=2, h_thrust=0.95, **RUGGED),
]
BY_KEY = {a.key: a for a in CANDIDATES}
