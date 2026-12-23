"""Version B3: B2 with less drag, less weight, a chosen wing section, a larger fin and a first look at balance on floats.

Every saving is an own estimate until the part is drawn and weighed. The doors, tail wheel cover and leg covers add weight and are counted.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from . import land as b2
from .core import KT, RHO0, Propeller, climb_rate, cruise, landing, speed_at_power, stall_speed, takeoff
from .uncertainty import run as spread

# what changes: kg without the 8 % margin
MASS = [("Light starter and alternator, no vacuum pump", -5.0), ("LiFePO4 battery instead of lead", -6.0), ("Seats of cloth on a tube frame", -5.0),
        ("Slim tail behind the cabin: about 3.5 m2 less skin, shorter tubes", -5.0), ("Fabric instead of panels on that tail", -4.0), ("One screen and one spare instrument, few wires", -4.0), ("Lightest 29-inch tyres, aluminium hubs", -6.0),
        ("Foam sandwich floor", -3.0), ("Thin paint, no filler", -2.0),
        ("Two-part doors and a stronger door frame", 5.0), ("Leg and damper covers", 3.0), ("Larger fin and rudder", 3.0), ("Tail wheel cover, strut end covers", 1.0)]
# drag area, m2
DRAG = [("Smooth covers on wheel arms and dampers", -0.030), ("Better air path through the engine cover", -0.014), ("Flush windows, smooth panel joints", -0.010),
        ("Covers where struts meet wing and body", -0.008), ("Sealed gaps at flaps, ailerons and tail", -0.008), ("Cover over the folded tail wheel", -0.003), ("Slim tail: less surface, minus a little for the step behind the cabin", -0.010),
        ("Door hinges and seams", 0.003), ("Larger fin", 0.004)]
CL_CLEAN = 1.45          # NACA 4415 at Reynolds number 3 million reaches 1.42 in the tunnel (TR 824, p. 142); whole wing about 10 % less, vortex fins give it back

MTOW = 930.0             # full weight, kg (decision D-54), only with the automatic propeller. B2 had 900; the wing was already sized for 940
S_V = 2.4                # fin and rudder, m2; B2 had 1.7
EMPTY = b2.EMPTY + b2.GROWTH * sum(kg for _, kg in MASS)
SIMPLE = replace(b2.AIRCRAFT, name="Portage B3, simple propeller", f0=b2.AIRCRAFT.f0 + sum(f for _, f in DRAG), cl_clean=CL_CLEAN)
# The automatic propeller is part of B3 (decision D-46). Weight in kg, installed, against the simple one of 12 kg.
# Published: MT three-blade 59 lb (27 kg); Whirl Wind two-blade of 80 inch 47 lb (21 kg), maker closed. Governor, oil line and control: about 2 kg (own estimate).
PROPELLER_KG = dict(simple=12.0, planned=29.0, light=22.0, heavy=37.0)
SIMPLE_EMPTY = EMPTY
extra = lambda kind: b2.GROWTH * (PROPELLER_KG[kind] - PROPELLER_KG["simple"])
AIRCRAFT = replace(SIMPLE, name="Portage B3", mtow=MTOW, prop=Propeller(b2.PROP_D, True, 0.97))
EMPTY = SIMPLE_EMPTY + extra("planned")
BATTERY_X = 4.30         # the 4 kg battery moves behind the cabin to balance the propeller
# extra cost of the propeller, USD: low, likely, high. Propeller 8,500 to 16,000, governor 3,100 to 6,100, control and gauge; minus the simple one
PROP_COST = dict(low=9000, likely=12000, high=18000)

# ---------------------------------------------------------------- wing section: read from the charts of NACA TR 824, pages 142 and 147
SECTIONS = {"NACA 4415": dict(reynolds=3.0e6, cl_max=1.42, cl_after=1.30, cl_rough=1.28, cd_cruise=0.0075, cm=-0.10),
            "NACA 23015": dict(reynolds=2.6e6, cl_max=1.50, cl_after=1.00, cl_rough=1.20, cd_cruise=0.0073, cm=-0.01)}   # cl_after: about 3 degrees beyond the stall
FLAP_CHECK = dict(clean=1.55, slotted=2.46, flap_deg=50, reynolds=3.4e6)   # a complete wing with slotted flaps over half its span, same report, table of airplane tests


# ---------------------------------------------------------------- balance and yaw stability
def lift_slope(ar: float) -> float:
    return 2 * math.pi * ar / (2 + math.sqrt(4 + ar * ar))


def yaw(s_v, arm, body_volume, s, b, fin_ar=1.55, floats=0.0, belly_fin=0.0, prop=0.005) -> float:
    """Weathercock stability per radian: fin minus slender bodies (Munk). body_volume counts the side view as a round body, m3."""
    return 0.9 * lift_slope(fin_ar) * (s_v + belly_fin) * arm / (s * b) - 2 * (0.80 * body_volume + 0.90 * floats) / (s * b) - prop


# side view of the body: x, bottom, top. B2 tapers in one line to the tail; B3 has a cabin that ends behind the wing and a slim tail.
SIDE_B2 = [(0.22, 1.12, 1.50), (0.35, 1.00, 1.56), (1.10, 0.80, 1.61), (1.42, 0.76, 1.64), (1.95, 0.76, 2.12), (3.20, 0.76, 2.12), (3.90, 0.82, 2.06), (6.95, 1.36, 1.62)]
SIDE_B3 = [(0.22, 1.12, 1.50), (0.35, 1.00, 1.56), (1.10, 0.80, 1.61), (1.42, 0.76, 1.64), (1.95, 0.76, 2.12), (3.10, 0.76, 2.12), (3.60, 0.76, 1.99), (4.60, 1.09, 1.72), (5.15, 1.25, 1.70), (6.95, 1.36, 1.62)]


def body_volume(side) -> float:
    """Integral of pi/4 h2 along the body, m3."""
    x, lo, hi = np.array(side).T
    g = np.linspace(x[0], x[-1], 400)
    return float(np.trapezoid(math.pi / 4 * (np.interp(g, x, hi) - np.interp(g, x, lo)) ** 2, g))


CG_X = b2.WING_LE + 0.33 * b2.CHORD
FLOAT_L = 846.0          # each, as the 80 % reserve rule asks at 940 kg


def stability() -> dict:
    s, b, arm = b2.S, b2.SPAN, 6.75 - CG_X
    x1 = lambda s_v, side=SIDE_B3, **k: yaw(s_v, arm, body_volume(side), s, b, **k)
    pair = 2 * FLOAT_L / 1000
    pitch_loss = 2 * 0.90 * pair / (s * b2.CHORD) / (0.9 * lift_slope(b * b / s))      # floats move the neutral point forward, in chords
    worst = min(x["static_margin_pct"] for x in balance().values())
    belly = 0.0
    while x1(S_V, floats=pair, belly_fin=belly) < 0.050:
        belly += 0.01
    # on the water: how far floats keep the propeller and wings steady
    afloat = b2.DESIGN_MASS / 1000 / 2                                               # m3 of water pushed aside by one float
    draft, keel_to_deck, wl, beam, gap = 0.36, 0.62, 4.3, 0.70, 2.10
    area = 0.78 * wl * beam
    water_z = b2.PROP_Z - b2.PROP_D / 2 - 0.46                                       # propeller tip 0.46 m above calm water
    lift_cg = 1.25 - water_z + draft / 2
    return dict(cessna_172=yaw(1.7, 4.9, 4.0, 16.2, 11.0), b2=x1(b2.S_V, SIDE_B2), b3=x1(S_V), b3_floats=x1(S_V, floats=pair), belly_fin=belly, aim=0.050,
                pitch_loss_pct=100 * pitch_loss, worst_margin_wheels_pct=worst, worst_margin_floats_pct=worst - 100 * pitch_loss,
                deck_to_body=b2.FLOOR_Z - (water_z - draft + keel_to_deck), water_z=water_z,
                roll_gm=2 * area * (gap / 2) ** 2 / (2 * afloat) - lift_cg, pitch_gm=2 * 0.7 * beam * wl**3 / 12 / (2 * afloat) - lift_cg)


# where the changes sit: kg, x, z, in the order of MASS
STATIONS = [(0.75, 1.3), (1.20, 1.3), (2.35, 1.2), (5.2, 1.5), (5.2, 1.5), (1.45, 1.5), (1.95, 0.4), (3.0, 0.8), (3.2, 1.5), (2.3, 1.5), (1.7, 0.6), (6.6, 2.2), (4.5, 1.3)]


def balance_items(propeller_kg=PROPELLER_KG["planned"], battery_x=BATTERY_X) -> list:
    """Empty aircraft: kg, x, z."""
    items = [(b2.GROWTH * v, *b2.POSITIONS[k]) for k, v in b2.PARTS.items()] + [(b2.GROWTH * kg, *at) for (_, kg), at in zip(MASS, STATIONS)]
    return items + [(b2.GROWTH * (propeller_kg - PROPELLER_KG["simple"]), 0.13, 1.33), (-4 * b2.GROWTH, 1.2, 1.3), (4 * b2.GROWTH, battery_x, 1.3)]


def load_items(crew, bags, fuel) -> list:
    return [(crew, b2.SEAT_X, 1.25), (bags, b2.BAG_X, 1.05), (fuel, b2.WING_LE + 0.40 * b2.CHORD, 2.18)]


def centre(items) -> dict:
    m = sum(i[0] for i in items)
    x, z = (sum(i[0] * i[k] for i in items) / m for k in (1, 2))
    return dict(static_margin_pct=100 * (b2.neutral_point() - (x - b2.WING_LE) / b2.CHORD), behind_wheels_deg=math.degrees(math.atan2(x - b2.MAIN_X, z)))


def balance(propeller_kg=PROPELLER_KG["planned"], battery_x=BATTERY_X) -> dict:
    out, empty = {}, SIMPLE_EMPTY + b2.GROWTH * (propeller_kg - PROPELLER_KG["simple"])
    for name, (crew, bags, fuel) in b2.LOADINGS.items():
        fuel = min(b2.TANK_L * b2.O320.fuel_density, MTOW - empty - crew - bags) if fuel is None else fuel
        out[name] = centre(balance_items(propeller_kg, battery_x) + load_items(crew, bags, fuel))
    return out


def cases(pool) -> list[dict]:
    kw = dict(payload=b2.REQ.payload, tank_l=b2.TANK_L, targets=b2.TARGETS, high=True)
    half = replace(AIRCRAFT, f0=0.5 * (b2.AIRCRAFT.f0 + AIRCRAFT.f0))
    rows = [("B2", b2.AIRCRAFT, b2.EMPTY, 180, 500), ("B3", AIRCRAFT, EMPTY, 180, 1500), ("B3 with a light propeller, 22 kg", AIRCRAFT, SIMPLE_EMPTY + extra("light"), 180, 500),
            ("B3 with a heavy propeller, 37 kg", AIRCRAFT, SIMPLE_EMPTY + extra("heavy"), 180, 500), ("B3, if only half of the savings work", half, 0.5 * (b2.EMPTY + SIMPLE_EMPTY) + extra("planned"), 180, 500),
            ("B3 with 20 kg less in bags", AIRCRAFT, EMPTY, 160, 500), ("B3 with a simple propeller", SIMPLE, SIMPLE_EMPTY, 180, 500), ("B3 with a simple propeller, at 930 kg", replace(SIMPLE, mtow=MTOW), SIMPLE_EMPTY, 180, 500), ("B3 at the earlier full weight of 900 kg", replace(AIRCRAFT, mtow=b2.MTOW), EMPTY, 180, 500)]
    jobs = [pool.submit(spread, n, aircraft=a, empty=e, mtow=a.mtow, **(kw | dict(payload=p))) for _, a, e, p, n in rows]
    return [dict(name=r[0], empty=r[2], mtow=r[1].mtow, **j.result()) for r, j in zip(rows, jobs)]


def export(name: str, a, empty: float, s_v: float, side, tail_folds=True, tail=b2.TAIL_WHEEL, wing_z=b2.WING_Z) -> dict:
    """What the flight simulator needs to know about one version."""
    e = a.engine
    return dict(name=name, empty=empty, mtow=a.mtow, tank=b2.TANK_L, s=a.s, b=a.b, chord=b2.CHORD, f0=a.f0, e=a.e, clClean=a.cl_clean, clTo=a.cl_to, clLd=a.cl_ld, dcdTo=a.dcd_to, dcdLd=a.dcd_ld,
                pTo=e.p_to, bsfc=e.bsfc, pMc=e.p_mc, fuelDensity=e.fuel_density, propD=a.prop.diameter, install=a.prop.install, auto=a.prop.constant_speed, tyre=list(a.tyre), sv=s_v, tailFolds=tail_folds,
                tailDrag=0.012, engine=e.name, cnBeta=yaw(s_v, 6.75 - CG_X, body_volume(side), a.s, a.b), side=side,
                cg=[CG_X, 1.38], mainX=b2.MAIN_X, track=b2.TRACK, tail=list(tail), prop=[b2.PROP_X, b2.PROP_Z], wing=[b2.WING_LE, wing_z])


def reference(a) -> dict:
    """The model's own figures, shown beside the simulator's and used to test it."""
    return dict(stall_ld=stall_speed(a, a.cl_ld) / KT, stall_clean=stall_speed(a, a.cl_clean) / KT, grass=takeoff(a)["run"], sand=takeoff(a, "soft sand")["run"], hot=takeoff(a, h=2000, d_temp=20)["run"],
                climb=climb_rate(a, 0, a.mtow, takeoff_power=True), kt75=speed_at_power(a, 0.75 * a.engine.p_mc, 2440, 0.95 * a.mtow) / KT, landing=landing(a)["run"])


def study(pool) -> dict:
    ac = AIRCRAFT
    rows = cases(pool)
    light = replace(ac, mtow=EMPTY + 90 + 22)
    versions = [export("B2", b2.AIRCRAFT, b2.EMPTY, b2.S_V, SIDE_B2), export("B3", AIRCRAFT, EMPTY, S_V, SIDE_B3), export("B3, simple propeller", SIMPLE, SIMPLE_EMPTY, S_V, SIDE_B3)]
    refs = {v["name"]: reference(a) for v, a in zip(versions, (b2.AIRCRAFT, AIRCRAFT, SIMPLE))}
    return dict(empty=EMPTY, body_volumes=[body_volume(SIDE_B2), body_volume(SIDE_B3)], f0=ac.f0, f0_b2=b2.AIRCRAFT.f0, mass=[dict(item=i, kg=k) for i, k in MASS], drag=[dict(item=i, m2=f) for i, f in DRAG], sections=SECTIONS, flap_check=FLAP_CHECK,
                stability=stability(), balance=balance(), balance_battery_front=balance(battery_x=1.2), propeller=dict(kg=PROPELLER_KG, cost=PROP_COST, simple_empty=SIMPLE_EMPTY), cases=rows, light_grass=takeoff(light)["run"], cruise={v: cruise(ac, v * KT, 2440, 0.95 * MTOW) for v in (80, 90, 100, 110)}, versions=versions, refs=refs)
