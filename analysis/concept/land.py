"""Version B2: a land aircraft first, propeller in front, high wing, tailwheel. Floats and skis bolt on later.

Axes: x aft from the propeller, y right, z up from level ground with the fuselage level. Metres and kilograms.
A starting point for design work. Nothing here is a drawing to build from.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from .benchmarks import IO360_180, R914, R915IS, R916IS
from .core import G, KT, RHO0, Aircraft, Engine, Hull, Propeller, climb_rate, cruise, drag, landing, shaft_power, speed_at_power, stall_speed, takeoff, thrust
from .cost import Ownership
from .sizing import BY_KEY, Requirements, drag_area, empty_mass
from .uncertainty import TARGETS as B1_TARGETS, run as spread

# Used engines: asking prices seen in 2026, own estimates for installed mass.
R912ULS = Engine("Rotax 912 ULS, 100 hp", 73.5, 69.0, 0.285, 85, 0, 0.745, 2000, 18000)
O320 = Engine("Used Lycoming O-320, 160 hp", 119.0, 119.0, 0.275, 145, 0, 0.72, 2000, 16000)
O360 = replace(IO360_180, name="Used Lycoming O-360, 180 hp", price=25000)
ENGINES = (R912ULS, R914, O320, O360, R915IS, R916IS)

REQ = Requirements(payload=180.0, range_nm=350.0)            # two people of 140 kg together, 40 kg of bags
TARGETS = {k: v for k, v in B1_TARGETS.items() if k not in ("water_run", "useful")} | dict(
    useful=("high", 235, 260), high_run=("low", 300, 220), high_climb=("high", 2.0, 3.0), fast_kt=("high", 100, 108))

# ---------------------------------------------------------------- geometry
MTOW, DESIGN_MASS, S, SPAN = 900.0, 940.0, 18.0, 11.8        # normal full weight; weight the structure is made for (floats)
CHORD = S / SPAN
WING_LE, WING_Z = 1.72, 2.20
PROP_X, PROP_Z, PROP_D = 0.10, 1.33, 2.03
MAIN_X, TYRE, TRACK = 1.68, (0.74, 0.28), 2.10
TAIL_R, TAIL_PIVOT, TAIL_DOWN, TAIL_TURN = 0.13, (6.10, 1.42), (6.45, 1.20), 35.0   # tail wheel: radius, leg hinge, wheel centre when down, degrees it swings up
TAIL_WHEEL = (TAIL_DOWN[0], TAIL_DOWN[1] - TAIL_R)          # its lowest point
TAIL_FOLD_KG = 3.0                                          # folding leg, spring, latch and a skid that takes the landing if it stays up
S_H, S_V, TAIL_X, TAIL_Z = 3.4, 1.7, 6.55, 1.62
LENGTH = 7.15
FLOOR_Z, ROOF_Z, CABIN_W, WALL = 0.76, 2.12, 1.16, 0.035
FIREWALL_X, SEAT_X, BAG_X = 1.10, 2.30, 3.20
TANK_L = 130.0
GROWTH = 1.08
TOUGH_KG = 20.0   # beyond a normal bush plane: thicker cabin tubes, stronger arms and tail, belly and stone guards

ARCH = replace(BY_KEY["A"], key="B2", label="Front propeller, high wing, tailwheel", tyre=TYRE, extra_f=0.178, body_f=0.240, prop_d=PROP_D,
               cl_to=1.90, cl_ld=2.25, aspect=SPAN**2 / S)   # 29-inch soft tyres on two fixed sprung arms; slotted flaps, drooping ailerons, vortex fins
# Drag is set from real bush planes, not from a build-up. Cruise speeds give 0.62 m2 for the Husky on small tyres, about 0.80 on 31-inch ones,
# 0.68 for the Carbon Cub FX-3 and 0.80 for the Super Cub. See drag_check().


def parts(e: Engine = O320, auto_prop=False, arch=ARCH, m=DESIGN_MASS, s=S, tank=TANK_L) -> dict:
    p = empty_mass(arch, s, m, e.p_to, 2, tank, e.m_inst)
    p["propeller"] = 22.0 if auto_prop else 12.0
    p["layout_specific"] += TOUGH_KG + TAIL_FOLD_KG
    return p


def aircraft(e: Engine = O320, auto_prop=False, arch=ARCH, m=MTOW, s=S, name="X1 version B2") -> Aircraft:
    return Aircraft(name, m, s, math.sqrt(arch.aspect * s), sum(drag_area(arch, s, m).values()), e, Propeller(PROP_D, auto_prop, 0.97), 1.55, arch.cl_to, arch.cl_ld,
                    0.80, 0.025, 0.070, 0.0, 0.10, TAIL_X - 2.1, None, arch.tyre)


PARTS = parts()
EMPTY = GROWTH * sum(PARTS.values())
AIRCRAFT = aircraft()


# ---------------------------------------------------------------- balance
POSITIONS = dict(wing=(WING_LE + 0.42 * CHORD, WING_Z), tail=(TAIL_X + 0.15, 1.60), body=(3.00, 1.40), gear=(1.95, 0.55), propulsion=(0.68, 1.33),
                 propeller=(PROP_X, PROP_Z), fuel_system=(WING_LE + 0.45, 2.15), controls=(2.9, 1.5), electrical_avionics=(1.45, 1.5), cabin=(2.35, 1.3),
                 parachute=(3.35, 2.0), finish_and_marine=(3.2, 1.6), layout_specific=(2.0, 1.0))
# front row (kg), bags, fuel
LOADINGS = {"both people, bags, full weight": (140, 40, None), "both people, bags, little fuel": (140, 40, 12), "tall pilot alone, little fuel": (90, 0, 12),
            "light pilot alone, little fuel": (50, 0, 12), "light pilot alone, full tanks": (50, 0, 93), "tall pilot, 70 kg of bags": (90, 70, 40)}


def centre_of_mass(crew=140.0, bags=40.0, fuel=None):
    fuel = min(TANK_L * O320.fuel_density, MTOW - EMPTY - crew - bags) if fuel is None else fuel
    items = [(GROWTH * v, *POSITIONS[k]) for k, v in PARTS.items()] + [(crew, SEAT_X, 1.25), (bags, BAG_X, 1.05), (fuel, WING_LE + 0.40 * CHORD, 2.18)]
    m = sum(i[0] for i in items)
    return m, sum(i[0] * i[1] for i in items) / m, sum(i[0] * i[2] for i in items) / m


def neutral_point() -> float:
    a_w, a_t = (2 * math.pi * ar / (2 + math.sqrt(4 + ar * ar)) for ar in (SPAN**2 / S, 3.8))
    volume = S_H * (TAIL_X - (WING_LE + 0.25 * CHORD)) / (S * CHORD)
    return 0.25 + 0.90 * volume * (a_t / a_w) * (1 - 2 * a_w / (math.pi * SPAN**2 / S)) - 0.05   # 0.05: fuselage and front propeller


def balance() -> dict:
    out, slope = {}, math.atan2(TAIL_WHEEL[1], TAIL_WHEEL[0] - MAIN_X)
    for name, load in LOADINGS.items():
        m, x, z = centre_of_mass(*load)
        out[name] = dict(mass=m, cg_pct=100 * (x - WING_LE) / CHORD, static_margin_pct=100 * (neutral_point() - (x - WING_LE) / CHORD),
                         behind_wheels_deg=math.degrees(math.atan2(x - MAIN_X, z)),          # fuselage level: braking tips the nose over below about 15
                         tail_wheel_share=100 * ((x - MAIN_X) * math.cos(slope) + z * math.sin(slope)) / math.hypot(TAIL_WHEEL[0] - MAIN_X, TAIL_WHEEL[1]))
    return dict(loads=out, neutral_point_pct=100 * neutral_point(), parked_nose_up_deg=math.degrees(slope), prop_clearance_level=PROP_Z - PROP_D / 2)


# ---------------------------------------------------------------- cabin
def person(height: float, recline: float = 15.0, cushion: float = 0.0) -> dict:
    """Space one seated person needs, from usual body proportions (sitting height 0.52, buttock to heel 0.61 of body height)."""
    pan = FLOOR_Z + 0.20 + cushion
    head = pan + 0.52 * height * math.cos(math.radians(recline))
    return dict(head_z=head, head_room=ROOF_Z - WALL - head, eye_z=head - 0.115, leg=0.61 * height)


def cabin() -> dict:
    tall, short = person(2.00), person(1.60, cushion=0.10)
    return dict(tall=tall, short=short, pedal_travel=0.61 * (2.00 - 1.60), width=CABIN_W - 2 * WALL, sleeping_length=2.10, height=ROOF_Z - FLOOR_Z - 2 * WALL,
                cargo_litres=1000 * 1.15 * 0.95 * (CABIN_W - 2 * WALL) * 0.80)


# ---------------------------------------------------------------- engines, choices, floats
def sized(e: Engine, auto_prop=False, arch=ARCH, r=REQ, extra_kg=0.0) -> dict:
    """Closes mass and wing area for one real engine at the same stall speed."""
    m = 850.0
    for _ in range(40):
        s = m * G / (0.5 * RHO0 * (38.0 * KT) ** 2 * arch.cl_ld)
        ac = aircraft(e, auto_prop, arch, m, s, e.name)
        c = cruise(ac, r.v_cruise_kt * KT, r.h_cruise, 0.95 * m)
        fuel = c["lph"] * e.fuel_density * (r.range_nm / r.v_cruise_kt + r.reserve_h) + 0.1 * e.p_mc * e.sfc(e.p_mc)
        empty = GROWTH * (sum(parts(e, auto_prop, arch, m * 1.05, s).values()) + extra_kg)
        new = empty + r.payload + fuel
        if abs(new - m) < 0.2:
            break
        m += 0.7 * (new - m)
    t = takeoff(ac)
    return dict(name=e.name, auto_prop=auto_prop, mtow=m, empty=empty, wing=s, grass=t["run"], over_15m=t["obstacle"], soft_sand=takeoff(ac, "soft sand")["run"],
                climb=climb_rate(ac, 0, m), high_run=takeoff(ac, h=2000, d_temp=20)["run"], high_climb=climb_rate(ac, 2000, m, d_temp=20),
                l_100km=c["l_100km"], lph=c["lph"], price=e.price)


def choices() -> list[dict]:
    """What each shape costs with the same engine and mission."""
    fold = replace(ARCH, extra_f=0.053)
    rows = [("B2 as drawn: main wheels fixed, two side by side", ARCH, 0), ("Wheels that fold away", fold, 30), ("One seat behind the other", replace(ARCH, body_f=0.200, body_m=56), 0),
            ("Nosewheel instead of tailwheel", replace(ARCH, extra_f=0.215), 9), ("Smaller 21-inch tyres", replace(ARCH, extra_f=0.108, tyre=(0.53, 0.20)), -14),
            ("Bigger 31-inch tyres", replace(ARCH, extra_f=0.203, tyre=(0.79, 0.33)), 12), ("No parachute", ARCH, -(0.027 * DESIGN_MASS + 5))]
    return [sized(O320, False, a, extra_kg=kg) | dict(choice=n) for n, a, kg in rows]


GEAR_KG = GROWTH * PARTS["gear"]
# floats: pair with struts and wires kg, drag area m2, cost USD
FLOATS = {"Straight floats, home-made in foam and glass": (110.0, 0.22, 10000), "Bought amphibious floats with wheels": (150.0, 0.26, 30000)}


def on_floats() -> list[dict]:
    rows = []
    for name, (kg, f, cost) in FLOATS.items():
        m = DESIGN_MASS
        empty = EMPTY - GEAR_KG + kg
        a = replace(aircraft(m=m), f0=AIRCRAFT.f0 - ARCH.extra_f + f, h_thrust=0.35, hull=Hull(1.12 * (m / 750) ** (1 / 3), 20, 1.05))
        for e_name, ac in ((O320.name, a), ("the same with an automatic propeller", replace(a, prop=Propeller(PROP_D, True, 0.97)))):
            extra = 0 if ac is a else 10 * GROWTH
            old = replace(ac, hull=replace(ac.hull, old=1.0))
            c = cruise(ac, 90 * KT, 2440, 0.95 * m)
            rows.append(dict(name=name, engine=e_name, empty=empty + extra, useful=m - empty - extra, water=takeoff(ac, "water")["run"], water_worst=takeoff(old, "water")["run"],
                             water_hot=takeoff(ac, "water", h=1500, d_temp=20)["run"], water_hot_worst=takeoff(old, "water", h=1500, d_temp=20)["run"],
                             climb=climb_rate(ac, 0, m), l_100km=c["l_100km"], cost=cost, litres_each=1.8 * m / 2))
    return rows


STRUT_Y, STRUT_DROP = 2.75, 1.38                             # where the strut meets the wing, and how far down its lower end is


def loads(m=DESIGN_MASS, n=3.8, factor=1.5) -> dict:
    """First loads for the structure: manoeuvre, gust (old Part 23 gust formula) and strut pull. Hand formulas, to be redone by an engineer."""
    ws, a_w = m * G / S, 2 * math.pi * (SPAN**2 / S) / (2 + math.sqrt(4 + (SPAN**2 / S) ** 2))
    vs1 = stall_speed(AIRCRAFT, AIRCRAFT.cl_clean, m)
    def gust(v, u, mass):
        w = mass * G / S
        mu = 2 * (mass / S) / (RHO0 * CHORD * a_w)
        return 1 + 0.88 * mu / (5.3 + mu) * RHO0 * u * v * a_w / (2 * w)
    half = 0.5 * (n * factor) * (m - GROWTH * PARTS["wing"]) * G                    # lift one wing hands to the body and strut
    arm, root = 0.44 * SPAN / 2, CABIN_W / 2
    angle = math.atan2(STRUT_DROP, STRUT_Y - root)
    pull = half * (arm - root) / ((STRUT_Y - root) * math.sin(angle))
    vc = 110 * KT
    return dict(limit=n, ultimate=n * factor, wing_kg_m2=ws / G, va_kt=vs1 * math.sqrt(n) / KT, gust_cruise=gust(vc, 15.24, m), gust_light=gust(vc, 15.24, EMPTY + 62),
                gust_light_90=gust(90 * KT, 15.24, EMPTY + 62), test_load_per_wing_kg=half / G, strut_pull_kn=pull / 1000, strut_steel_mm2=pull / 460, strut_push_in_wing_kn=pull * math.cos(angle) / 1000)


def drag_check() -> list[dict]:
    """Drag area that makes real aircraft reach their published cruise speed at 75 % power."""
    # name, mass, wing, span, engine, power kW, automatic propeller, cruise kt, height m
    known = [("Aviat Husky, small tyres", 907, 17.0, 10.82, O360, 100.5, True, 121, 2300), ("Aviat Husky, 31-inch tyres (one owner)", 907, 17.0, 10.82, O360, 100.5, True, 108, 2300),
             ("Carbon Cub FX-3", 907, 16.24, 10.4, O360, 100.5, True, 117, 2300), ("Super Cub 150", 794, 16.58, 10.73, O320, 84.0, False, 100, 1500)]
    rows = []
    for name, m, s, span, e, p, auto, kt, h in known:
        lo, hi = 0.1, 2.5
        for _ in range(40):
            f = 0.5 * (lo + hi)
            lo, hi = (lo, f) if shaft_power(Aircraft(name, m, s, span, f, e, Propeller(PROP_D, auto, 0.97), e=0.78), kt * KT, h, 0.95 * m) > p else (f, hi)
        rows.append(dict(name=name, f0=f))
    return rows


# ---------------------------------------------------------------- short bursts of help
#        name, kg, extra drag m2, extra shaft kW, thrust(v, t) in N, does it keep the aircraft up without the engine?
AIDS = [("Nothing added", 0, 0.0, 0, None, "no"), ("Automatic propeller", 11, 0.0, 0, None, "no"), ("Nitrous oxide, +30 kW for 60 s", 14, 0.0, 30, None, "no"),
        ("Two small jets, 550 N each", 32, 0.010, 0, lambda v, t: 1100 * (1 - 0.004 * v), ""), ("Two solid rockets, 1100 N each, 12 s", 47, 0.010, 0, lambda v, t: 2200 if t < 12 else 0, "for 12 seconds"),
        ("Two electric folding propellers, 20 kW each", 100, 0.006, 0, lambda v, t: 2 * thrust(20000, v, RHO0, Propeller(1.2, True, 0.90)), ""), ("40 kg left at home", -40, 0.0, 0, None, "no")]


def aids() -> list[dict]:
    rows = []
    for name, kg, f, kw, push, stay in AIDS:
        a = replace(AIRCRAFT, f0=AIRCRAFT.f0 + f, engine=replace(O320, p_to=O320.p_to + kw), prop=Propeller(PROP_D, name.startswith("Automatic"), 0.97))
        out = dict(name=name, kg=kg)
        for label, m in (("full", MTOW), ("light", EMPTY + 112)):
            mm = m + kg if label == "full" or kg > 0 else m
            v = 1.25 * stall_speed(a, a.cl_clean, mm)
            need = drag(a, v, RHO0, mm) + 0.15 * 0.5 * RHO0 * v * v   # with the stopped propeller
            out[label] = dict(run=takeoff(a, m=mm, assist=push)["run"], high=takeoff(a, m=mm, h=2000, d_temp=20, assist=push)["run"],
                              holds_height=None if push is None else push(v, 5) / need)
        rows.append(out | dict(stays_up=stay))
    return rows


def battery_flight(kg=200.0, kwh_per_kg=0.20) -> dict:
    """Battery instead of engine and fuel: hours and distance at 75 kt with a 20 % reserve."""
    p = shaft_power(AIRCRAFT, 75 * KT, 600, MTOW) / 0.90
    return dict(pack_kg=kg, minutes=60 * 0.8 * kg * kwh_per_kg / p, nm=75 * 0.8 * kg * kwh_per_kg / p)


# ---------------------------------------------------------------- money: item, low, likely, high, thrifty (USD), how
BUILD = [("Used engine, inspected, with accessories", 14000, 20000, 32000, 14000, "running engine from a flying aircraft, with its papers"),
         ("Parachute", 10000, 13000, 19000, 13000, "kept; bought last"),
         ("Wings and tail: wood, foam, glass, fabric", 8000, 11000, 17000, 9000, "own work, wood bought in one lot"),
         ("Independent engineering review and load tests", 4000, 9000, 25000, 6000, "you prepare the files; the review stays"),
         ("Wheels, big tyres, brakes, arms, dampers", 5000, 8000, 12000, 6000, "used brakes, off-road car dampers after tests"),
         ("Steel cabin frame and rear fuselage", 4000, 7000, 12000, 5500, "pre-cut tubes, you tack, a certified welder finishes"),
         ("Instruments, radio, transponder", 4000, 7000, 14000, 4000, "daylight basics, partly used"),
         ("Controls, fuel system, hardware", 4000, 6000, 10000, 5000, "parts from a scrapped aircraft"),
         ("Tools and jigs", 3000, 6000, 12000, 3000, "you own part of them"),
         ("Engine mount, cowling, exhaust, battery", 3000, 5000, 8000, 3500, "used exhaust and mount as a base"),
         ("Windows, doors, seats, sleeping floor", 2500, 4000, 7000, 3000, "flat or single-curve windows"),
         ("Inspection, registration, first insurance", 2500, 4000, 8000, 3000, "volunteer counsellors first"),
         ("Propeller, pitch set on the ground", 2000, 3500, 6000, 2500, "used"),
         ("Paint and corrosion protection", 1500, 2500, 5000, 1500, "one plain colour"),
         ("Mock-up and scale model", 500, 1500, 3000, 1000, "scrap wood")]
CONTINGENCY = 0.15


def money() -> dict:
    rng = np.random.default_rng(3)
    k = 1 + CONTINGENCY
    p10, p50, p90 = np.percentile(k * sum(rng.triangular(a, m, h, 20000) for _, a, m, h, _, _ in BUILD), (10, 50, 90))
    likely, thrifty = (k * sum(i[j] for i in BUILD) for j in (2, 4))
    lph = cruise(AIRCRAFT, 90 * KT, 2440, 0.95 * MTOW)["lph"]
    own = Ownership("B2, self-built", 0, lph, 1.90, 30000, 2000, 900, 0.0, 1800, 600, 10.0, 1.0, 900)
    return dict(items=[dict(item=i, low=a, likely=m, high=h, thrifty=t, how=w) for i, a, m, h, t, w in BUILD], likely=likely, thrifty=thrifty,
                thrifty_no_parachute=thrifty - k * 13000, p10=float(p10), p50=float(p50), p90=float(p90), per_hour={h: own.total(h) for h in (50, 100, 200)})


def fast_range(kt=108.0, reserve=0.75) -> float:
    lph = cruise(AIRCRAFT, kt * KT, 2440, 0.95 * MTOW)["lph"]
    return ((min(TANK_L, (MTOW - EMPTY - REQ.payload) / O320.fuel_density) - 5) / lph - reserve) * kt


def levers(kw: dict, pool) -> list[dict]:
    """Chance to meet every limit after one change, or several."""
    slick = replace(AIRCRAFT, f0=0.9 * AIRCRAFT.f0)
    auto = lambda a: replace(a, prop=replace(a.prop, constant_speed=True))
    cases = [("B2 as it is", AIRCRAFT, 0, 40), ("25 kg heavier", AIRCRAFT, 25, 40), ("25 kg lighter", AIRCRAFT, -25, 40), ("20 kg less in bags", AIRCRAFT, 0, 20), ("10 % less drag", slick, 0, 40),
             ("Tail wheel that stays out", replace(AIRCRAFT, f0=AIRCRAFT.f0 + 0.012), -TAIL_FOLD_KG * GROWTH, 40),
             ("Big main wheels that fold away", replace(AIRCRAFT, f0=AIRCRAFT.f0 - 0.125), 30 * GROWTH, 40), ("Automatic propeller", auto(AIRCRAFT), 11, 40), ("10 % less drag and 25 kg lighter", slick, -25, 40), ("The same, with 20 kg less in bags", slick, -25, 20),
             ("All of these, with an automatic propeller", auto(slick), -14, 20)]
    rows, jobs = [], [pool.submit(spread, 500, aircraft=a, mtow=MTOW, empty=EMPTY + kg, **(kw | dict(payload=140 + bags))) for _, a, kg, bags in cases]
    for (n, a, kg, bags), job in zip(cases, jobs):
        r = job.result()
        rows.append(dict(name=n, kg=kg, all_musts=r["all_musts"], range_nm=r["range_nm"]["p50"], l_100km=r["l_100km"]["p50"], fast_kt=r["fast_kt"]["p50"], high_run=r["high_run"]["p50"]))
    return rows


def study(pool, n: int = 1500) -> dict:
    ac, c = AIRCRAFT, cruise(AIRCRAFT, 90 * KT, 2440, 0.95 * MTOW)
    kw = dict(payload=REQ.payload, tank_l=TANK_L, targets=TARGETS, high=True)
    mc = lambda e, auto, k: pool.submit(spread, k, aircraft=aircraft(e, auto), mtow=MTOW, empty=GROWTH * sum(parts(e, auto).values()), **kw)
    middle, by_engine = mc(O320, False, n), [(e, a, mc(e, a, 400)) for e, a in ((R912ULS, False), (R914, False), (O320, False), (O320, True), (O360, False), (R915IS, True))]
    light = replace(ac, mtow=EMPTY + 90 + 22)
    surfaces = ("paved", "short grass", "rough dirt track", "gravel", "long grass", "firm sand", "soft wet ground", "soft sand")
    return dict(mtow=MTOW, empty=EMPTY, mass_parts={k: GROWTH * v for k, v in PARTS.items()}, f0=ac.f0, takeoff={s: takeoff(ac, s)["run"] for s in surfaces},
                light_mass=light.mtow, light_grass=takeoff(light)["run"], landing=landing(ac), landing_paved=landing(ac, "paved"), cruise={v: cruise(ac, v * KT, 2440, 0.95 * MTOW) for v in (80, 90, 100, 110)},
                high={h: dict(run=takeoff(ac, h=h, d_temp=20)["run"], over_15m=takeoff(ac, h=h, d_temp=20)["obstacle"], climb=climb_rate(ac, h, MTOW, d_temp=20)) for h in (0, 1500, 2000, 3000)},
                uncertainty=middle.result(), engines_all_musts=[dict(name=e.name, auto_prop=a, all_musts=f.result()["all_musts"]) for e, a, f in by_engine],
                levers=levers(kw, pool), speed_75=speed_at_power(ac, 0.75 * O320.p_mc, 2440, 0.95 * MTOW) / KT, engines=[sized(e, a) for e in ENGINES for a in (False, True)], choices=choices(), floats=on_floats(), balance=balance(), cabin=cabin(), money=money(), loads=loads(), range_fast_nm=fast_range(), drag_check=drag_check(), aids=aids(), battery=battery_flight())
