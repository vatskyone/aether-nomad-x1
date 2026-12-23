"""Version B3 Plus: B3 improved where a Bearhawk Patrol beats it, and both aircraft put through the same calculation.

The Patrol's weight, wing and engine are published. Its drag is worked back from speeds and fuel flows owners report on 31-inch tyres.
Its lift with flaps is an own estimate, checked against a stall "in the 40s" mph. Savings on B3 are own estimates until parts are drawn, weighed or tested.
"""
from __future__ import annotations

from dataclasses import replace

from . import b3, land as b2
from .benchmarks import IO360_180
from .core import KT, Aircraft, Propeller, climb_rate, cruise, landing, speed_at_power, stall_speed, takeoff
from .uncertainty import run as spread

GPH = 3.785
MTOW = b2.DESIGN_MASS      # 940 kg, what the wing is already sized for
TANK_L = 260.0             # two wing tanks of 130 L instead of 65, the owner's idea. Weight, not room, limits the fuel with two people and full bags
IGNITION = 0.96            # fuel burned with the ignition, against without. Makers claim 8 to 15 % less; planned with 4
CL_TO, CL_LD, DCD_LD = 1.94, 2.34, 0.076   # slotted flaps 13 % longer, as drawn; the rear spar leaves no room for deeper ones. A complete wing with slotted flaps reached 2.46 in the tunnel, see b3.FLAP_CHECK
# item, kg without the 8 % margin, x, z
STEPS = [("Electronic ignition instead of magnetos", -2.0, 0.95, 1.33),
         ("Wing tanks of 2 x 130 L instead of 2 x 65 L, plywood over them", 10.0, 2.33, 2.18),
         ("Backup battery for one ignition unit", 1.0, 1.43, 1.42), ("Spars with thinner edges towards the tip", -1.6, 2.35, 2.24),
         ("Flaps 33 cm longer on each side, ailerons shorter", 1.5, 2.90, 2.20)]
KG = sum(s[1] for s in STEPS)
EMPTY = b3.EMPTY + b2.GROWTH * KG
OVER = 20.0                # kg: the detailed 3D model of B3 comes out 15 to 25 kg above its plan
ENGINE = replace(b2.O320, name="Used Lycoming O-320, 160 hp, electronic ignition", bsfc=IGNITION * b2.O320.bsfc)
AIRCRAFT = replace(b3.AIRCRAFT, name="Portage B3 Plus", mtow=MTOW, engine=ENGINE, cl_to=CL_TO, cl_ld=CL_LD, dcd_ld=DCD_LD)
# The O-360 was tried as the main choice and dropped: its weight costs more useful load than its power gives back.
BIG_ENGINE = replace(AIRCRAFT, engine=replace(b2.O360, bsfc=IGNITION * b2.O360.bsfc))
BIG_EMPTY = EMPTY + b2.GROWTH * (b2.O360.m_inst - b2.O320.m_inst)

# ---------------------------------------------------------------- Bearhawk Patrol
LB = 0.45359
PATROL_EMPTY, PATROL_MTOW, PATROL_TANK = 1153 * LB, 2000 * LB, 55 * GPH      # weighed by a builder in 2026; the maker says 1,150 lb
_patrol = lambda f0: Aircraft("Bearhawk Patrol", PATROL_MTOW, 180 * 0.0929, 33 * 0.3048, f0, IO360_180, Propeller(2.03, True, 0.97), 1.50, 1.80, 2.10,
                              0.80, 0.025, 0.070, 0.0, 0.10, 4.4, None, (0.79, 0.28))


def patrol_drag(kt: float, gph: float, h: float = 760.0) -> float:
    """Drag area that explains a reported true speed and fuel flow, at 90 % of full weight."""
    power = gph * GPH * IO360_180.fuel_density / IO360_180.bsfc
    lo, hi = 0.2, 1.5
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if speed_at_power(_patrol(mid), power, h, 0.9 * PATROL_MTOW) > kt * KT else (lo, mid)
    return lo


# low: owners report 115 to 120 kt true at 7.7 to 8.2 US gal/h on 31-inch tyres. High: the maker's 133 mph at 65 % power on such tyres, if flown at 2,440 m
F_LOW = 0.5 * (patrol_drag(120, 7.7) + patrol_drag(115, 8.2))
F_HIGH = patrol_drag(133 * 0.8690, 0.65 * IO360_180.p_mc * IO360_180.bsfc / IO360_180.fuel_density / GPH, 2440)
F_MID = (F_LOW + F_HIGH) / 2
PATROL = _patrol(F_MID)


def figures(ac, empty, tank, payload=180.0, trip_l=60.0) -> dict:
    """At its own full weight, and again with the same people, bags and fuel as the other aircraft."""
    dens, m = ac.engine.fuel_density, ac.mtow
    fuel = min(tank, (m - empty - payload) / dens)
    c = {v: cruise(ac, v * KT, 2440, 0.95 * m) for v in (90, 105)}
    trip = replace(ac, mtow=empty + payload + trip_l * dens)

    def field(a):
        w = a.mtow
        return dict(mass=w, grass=takeoff(a)["run"], sand=takeoff(a, "soft sand")["run"], hot=takeoff(a, h=2000, d_temp=20)["run"], climb=climb_rate(a, 0, w), climb_to=climb_rate(a, 0, w, takeoff_power=True), climb_hot=climb_rate(a, 2000, w, d_temp=20), landing=landing(a)["run"], stall=stall_speed(a, a.cl_ld) / KT)

    return dict(empty=empty, mtow=m, useful=m - empty, fuel_l=fuel, range_nm=((fuel - 5) / c[90]["lph"] - 0.5) * 90, l100_90=c[90]["l_100km"], l100_105=c[105]["l_100km"],
                kt75=speed_at_power(ac, 0.75 * ac.engine.p_mc, 2440, 0.95 * m) / KT, full=field(ac), trip=field(trip))


def balance(kg_over: float = 0.0) -> dict:
    out = {}
    for name, (crew, bags, fuel) in b2.LOADINGS.items():
        fuel = min(TANK_L * ENGINE.fuel_density, MTOW - EMPTY - crew - bags) if fuel is None else fuel
        items = b3.balance_items() + [(b2.GROWTH * s[1], s[2], s[3]) for s in STEPS] + b3.load_items(crew, bags, fuel)
        out[name] = b3.centre(items) | dict(mass=sum(i[0] for i in items))
    return out


SMALL_WHEELS = 0.08        # m2 of drag saved by small tyres, own estimate. Published cruise speeds give a Husky 0.62 on small tyres and about 0.80 on 31-inch ones
LOADS = [("One tall pilot, 20 kg of bags", 110.0), ("Two people, no bags", 140.0), ("Two people, 40 kg of bags", 180.0)]


def range_nm(ac, empty, tank, load, kt=90.0) -> tuple:
    """Litres and still-air range with half an hour in reserve."""
    fuel = min(tank, (ac.mtow - empty - load) / ac.engine.fuel_density)
    m = empty + load + 0.5 * fuel * ac.engine.fuel_density
    return fuel, ((fuel - 5) / cruise(ac, kt * KT, 2440, m)["lph"] - 0.5) * kt


# What can be done to the 160 hp engine. Dyno: one 160 hp O-320 gave about 133 hp with its ordinary exhaust and 157 hp with a tuned one.
# Weights are own estimates. The turbo row only keeps sea-level power up to 3,000 m; the boosted one raises it.
def TUNING(a, kg) -> list:
    e = lambda **k: replace(a, engine=replace(a.engine, **k))
    hp = lambda x: dict(p_to=0.7457 * x, p_mc=0.7457 * x)
    return [("160 hp engine if the ordinary exhaust leaves only 133 hp", e(**hp(133)), EMPTY), ("Tuned exhaust, higher compression, smoother ports: about 170 hp", e(bsfc=0.98 * a.engine.bsfc, **hp(170)), kg(4)),
            ("Turbo that only replaces thin air", e(crit_alt=3000, bsfc=1.02 * a.engine.bsfc), kg(20)), ("Turbo with extra boost, 190 hp for take-off only", e(crit_alt=3000, bsfc=1.06 * a.engine.bsfc, p_to=0.7457 * 190), kg(28))]


def ideas() -> list:
    """One change at a time on B3 Plus, then mixes: name, aircraft, empty weight. Every effect is an own estimate."""
    a, kg, growth = AIRCRAFT, (lambda x, base=EMPTY: base + b2.GROWTH * x), b2.GROWTH
    engine = lambda e: (replace(a, engine=e), kg(e.m_inst - b2.O320.m_inst))
    narrow = b2.ARCH.body_f * (1 - 1.00 / b2.CABIN_W)
    big = lambda **k: replace(BIG_ENGINE, **k)
    prop = replace(a.prop, diameter=2.13)
    return [("180 hp engine (O-360)", BIG_ENGINE, BIG_EMPTY), ("New turbo Rotax 916 iS, 160 hp", *engine(b2.R916IS)),
            *TUNING(a, kg),
            ("Electric boost of 15 kW for one minute", replace(a, engine=replace(a.engine, p_to=a.engine.p_to + 15)), kg(20)),
            ("Slats on the wing nose", replace(a, cl_to=2.30, cl_ld=2.85, f0=a.f0 + 0.03), kg(12)),
            ("Seats staggered by 30 cm, cabin 1.00 m wide", replace(a, f0=a.f0 - narrow), kg(-3)),
            ("Small wheels for travelling", replace(a, f0=a.f0 - SMALL_WHEELS, tyre=(0.50, 0.20)), kg(-10)),
            ("Wing 1 m longer, same area", replace(a, b=a.b + 1.0), kg(8)), ("Wing 1.5 m2 smaller, same span", replace(a, s=a.s - 1.5, f0=a.f0 - 1.5 * 0.0085), kg(-5)),
            ("Propeller of 2.13 m", replace(a, prop=prop), kg(2)),
            ("Lighter propeller, 22 kg", a, kg(-7)), ("Without the parachute", a, EMPTY - growth * b2.PARTS["parachute"]),
            ("Climb mix: 180 hp, propeller of 2.13 m, wing 1 m longer", big(prop=prop, b=a.b + 1.0), kg(10, BIG_EMPTY)),
            ("Speed mix: 180 hp, staggered seats, small wheels", big(f0=a.f0 - narrow - SMALL_WHEELS, tyre=(0.50, 0.20)), kg(-13, BIG_EMPTY)),
            ("Range mix: 160 hp, staggered seats, small wheels, wing 1 m longer", replace(a, f0=a.f0 - narrow - SMALL_WHEELS, tyre=(0.50, 0.20), b=a.b + 1.0), kg(-5)),
            ("All-round mix: 180 hp, staggered seats, propeller of 2.13 m and 22 kg, wing 1 m longer", big(f0=a.f0 - narrow, prop=prop, b=a.b + 1.0), kg(0, BIG_EMPTY))]


def study(pool) -> dict:
    kw = dict(payload=b2.REQ.payload, targets=b2.TARGETS, high=True)
    rows = [("B3 Plus", AIRCRAFT, EMPTY, TANK_L, 1500), ("B3 Plus, 20 kg heavier", AIRCRAFT, EMPTY + OVER, TANK_L, 800),
            ("B3 Plus with a 180 hp engine", BIG_ENGINE, BIG_EMPTY, TANK_L, 800), ("The same, 20 kg heavier", BIG_ENGINE, BIG_EMPTY + OVER, TANK_L, 800),
            ("B3 as it is, 20 kg heavier", b3.AIRCRAFT, b3.EMPTY + OVER, b2.TANK_L, 800)]
    jobs = [pool.submit(spread, n, aircraft=a, empty=e, mtow=a.mtow, tank_l=t, **kw) for _, a, e, t, n in rows]
    version = b3.export("B3 Plus", AIRCRAFT, EMPTY, b3.S_V, b3.SIDE_B3) | dict(tank=TANK_L)
    return dict(versions=[version], refs={"B3 Plus": b3.reference(AIRCRAFT)}, empty=EMPTY, mtow=MTOW, steps=[dict(item=s[0], kg=s[1]) for s in STEPS], balance=balance(),
                patrol_drag=[F_LOW, F_MID, F_HIGH], wing_limit_g=b2.loads()["limit"] * b2.DESIGN_MASS / MTOW,
                compare=dict(patrol=figures(PATROL, PATROL_EMPTY, PATROL_TANK), patrol_clean=figures(_patrol(F_LOW), PATROL_EMPTY, PATROL_TANK), patrol_draggy=figures(_patrol(F_HIGH), PATROL_EMPTY, PATROL_TANK),
                             b3=figures(b3.AIRCRAFT, b3.EMPTY, b2.TANK_L), plus=figures(AIRCRAFT, EMPTY, TANK_L), plus_heavy=figures(AIRCRAFT, EMPTY + OVER, TANK_L), plus_180=figures(BIG_ENGINE, BIG_EMPTY, TANK_L)),
                ideas=[dict(name=n, **figures(a, e, TANK_L), trips=[range_nm(a, e, TANK_L, kg) for _, kg in LOADS]) for n, a, e in ideas()],
                loads=[dict(name=n, kg=kg, **{k: range_nm(a, e, t, kg) for k, a, e, t in (('patrol', PATROL, PATROL_EMPTY, PATROL_TANK), ('b3', b3.AIRCRAFT, b3.EMPTY, b2.TANK_L), ('plus', AIRCRAFT, EMPTY, TANK_L), ('plus_heavy', AIRCRAFT, EMPTY + OVER, TANK_L))}) for n, kg in LOADS],
                cases=[dict(name=r[0], empty=r[2], mtow=r[1].mtow, **j.result()) for r, j in zip(rows, jobs)])
