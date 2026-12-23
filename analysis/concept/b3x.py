"""Version B3-X: the engineering of B3 with the look of the reference picture. All weights and drag areas are own estimates until drawn.

The limits are the same as for B3. The full weight is 930 kg, as for B3; the wing was already sized for 940 kg.
"""
from __future__ import annotations

from dataclasses import replace

from . import b3, land as b2
from .uncertainty import run as spread

MTOW = b3.MTOW
# item, kg, extra drag area m2 if built plainly, the same after shaping, x and z of the weight
LOOK = [("Bare metal wheel legs: oval tubes instead of round ones", -3.0, 0.030, 0.008, 1.75, 0.6),
        ("Light bar on the roof: low, with a smooth nose and tail", 2.0, 0.010, 0.004, 2.2, 2.4),
        ("Lamps on the wing: housings that blend into the wing nose", 1.6, 0.010, 0.005, 1.7, 2.3),
        ("Air scoop on the rear body: low and closed at the back", 0.8, 0.006, 0.003, 4.4, 1.8),
        ("Higher cabin and new windows", 4.0, 0.012, 0.012, 2.6, 1.7),
        ("Tall folding tail wheel leg", 4.0, 0.0, 0.0, 6.4, 1.3),
        ("Side compartment, belly pod, step", 1.5, 0.004, 0.004, 3.8, 1.0),
        ("Antennas", 0.4, 0.003, 0.003, 2.8, 2.3)]
KG = sum(r[1] for r in LOOK)
PLAIN, SHAPED = (sum(r[k] for r in LOOK) for k in (2, 3))
EMPTY = b3.EMPTY + b2.GROWTH * KG
DRAWN = 638.0              # kg, sum of the guessed weights of all parts in the detailed 3D model
TAIL_WHEEL = (6.45, 0.752)  # lowest point of the tall tail wheel leg in the 3D model, m: 9 degrees nose up when parked
WING_Z = b2.WING_Z + 0.08
# side view of the body, measured on the 3D model: x, bottom, top
SIDE = [(0.24, 1.07, 1.50), (0.60, 0.92, 1.60), (1.10, 0.80, 1.65), (1.30, 0.77, 1.72), (1.70, 0.76, 2.20), (3.00, 0.76, 2.20), (3.60, 0.76, 1.86), (4.60, 1.14, 1.78), (5.20, 1.24, 1.74), (6.90, 1.36, 1.62)]
AIRCRAFT = replace(b3.AIRCRAFT, name="Portage B3-X", mtow=MTOW, f0=b3.AIRCRAFT.f0 + SHAPED)


def balance() -> dict:
    """B3's balance items plus the look, at 930 kg."""
    out = {}
    base = b3.balance_items()
    for name, (crew, bags, fuel) in b2.LOADINGS.items():
        fuel = min(b2.TANK_L * b2.O320.fuel_density, MTOW - EMPTY - crew - bags) if fuel is None else fuel
        items = base + [(b2.GROWTH * r[1], r[4], r[5]) for r in LOOK] + b3.load_items(crew, bags, fuel)
        out[name] = b3.centre(items) | dict(mass=sum(i[0] for i in items))
    return out


def study(pool) -> dict:
    kw = dict(payload=b2.REQ.payload, tank_l=b2.TANK_L, targets=b2.TARGETS, high=True)
    at = lambda f=SHAPED, m=MTOW: replace(AIRCRAFT, f0=b3.AIRCRAFT.f0 + f, mtow=m)
    saved = replace(at(), engine=replace(AIRCRAFT.engine, bsfc=0.96 * AIRCRAFT.engine.bsfc))
    rows = [("B3-X", at(), EMPTY, 1500), ("B3-X built plainly, at 900 kg", at(PLAIN, 900.0), EMPTY, 800), ("B3-X shaped, at 900 kg", at(m=900.0), EMPTY, 800), ("B3-X built plainly, at 930 kg", at(PLAIN), EMPTY, 800),
            ("B3-X, if only half of the shaping works", at((PLAIN + SHAPED) / 2), EMPTY, 800), ("B3-X, 10 kg heavier than planned", at(), EMPTY + 10, 800),
            ("B3-X with an ignition that saves 4 % fuel", saved, EMPTY, 800),
            ("B3-X at the weight of the 3D model", at(), DRAWN, 800), ("The same, at 940 kg", at(m=940.0), DRAWN, 800), ("The same, at 940 kg and with that ignition", replace(saved, mtow=940.0), DRAWN, 800)]
    jobs = [pool.submit(spread, n, aircraft=a, empty=e, mtow=a.mtow, **kw) for _, a, e, n in rows]
    d = b2.DESIGN_MASS
    return dict(versions=[b3.export("B3-X", AIRCRAFT, EMPTY, b3.S_V, SIDE, tail=TAIL_WHEEL, wing_z=WING_Z)], refs={"B3-X": b3.reference(AIRCRAFT)}, mtow=MTOW, empty=EMPTY, kg=KG, plain=PLAIN, shaped=SHAPED, wing_limit_g=b2.loads()["limit"] * d / MTOW, landing_energy=MTOW / 900 - 1,
                look=[dict(item=r[0], kg=r[1], plain=r[2], shaped=r[3]) for r in LOOK], balance=balance(),
                cases=[dict(name=r[0], empty=r[2], mtow=r[1].mtow, **j.result()) for r, j in zip(rows, jobs)])
