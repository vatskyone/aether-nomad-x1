"""Baseline B1: geometry, mass and balance, hydrostatics and pitch checks.

Axes: x aft from the bow, y right, z up from the keel at the step. Metres and kilograms.
B1 follows the rule "rugged first": big soft tyres on long-travel arms, a strut-braced fabric wing, a belly clear of
the ground. It is a starting point for design work. Nothing here is a drawing to build from.
"""
from __future__ import annotations

import math

import numpy as np

from .benchmarks import R916IS
from .core import G, KT, RHO0, Aircraft, Hull, Propeller, stall_speed, thrust
from .sizing import BY_KEY, drag_area, empty_mass

ARCH = BY_KEY["C"]
MTOW, S, SPAN, CHORD = 980.0, 18.0, 12.0, 1.50
DESIGN_MASS = 990.0  # the structure is sized for this; also the limit of the largest suitable parachute found
WING_LE, WING_Z = 2.86, 1.58
STEP_X, STEP_H = 3.45, 0.085
PROP_X, PROP_Z, PROP_D = 4.55, 1.90, 1.78  # largest pusher size found in a catalogue for this engine
S_H, S_V, TAIL_X, TAIL_Z = 3.5, 2.0, 7.95, 1.90
BOOM_END = (8.5, 1.05)                           # lowest point at the tail end
LENGTH = 8.7  # bow to the back edge of the tailplane
MAIN_X, NOSE_X, GROUND_Z, TRACK = 3.75, 0.80, -0.36, 2.10
MAIN_TYRE, NOSE_TYRE = ARCH.tyre, (0.50, 0.20)   # diameter, width
# Main wheels sit on trailing arms, like the rear wheels of a 4x4. The same arm swings on, up into a wheel arch in the side float.
ARM_HINGE = (3.02, 0.46)                         # x, z; carried by the ring frame that also takes the wing and its struts
WHEEL_DOWN = (MAIN_X, GROUND_Z + MAIN_TYRE[0] / 2)
ARM = math.dist(ARM_HINGE, WHEEL_DOWN)
WHEEL_UP = (ARM_HINGE[0] + math.sqrt(ARM**2 - 0.27**2), ARM_HINGE[1] + 0.27)
WHEEL_KEEL = (ARM_HINGE[0] + math.sqrt(ARM**2 - (ARM_HINGE[1] - MAIN_TYRE[0] / 2) ** 2), MAIN_TYRE[0] / 2)  # tyre level with the keel
SHOCK = ((3.38, 0.22), (3.05, 0.76))             # x, z: on the arm 0.45 m behind its hinge, and on the ring frame
STRUT = ((3.15, 0.66, 0.80), (3.30, 2.95, 1.645))  # x, y, z at the hull and at the wing
SEAT_X, FUEL_CAPACITY_L = 2.25, 120.0
SPONSON = dict(x0=2.40, x1=4.45, y0=0.64, y1=1.26, z_in=0.36, z_out=0.42, z_top=0.90)  # side floats
WHEEL_SLOTS = ((2.91, 3.95, 0.11), (3.50, 4.25, 0.18))  # x from, x to, width of float lost to the arm and around the folded tyre
SILL_Z = 0.82  # lowest opening; buoyancy above this is not counted

# x, keel z, chine z, chine half-beam, deck z, deck half-beam
HULL = np.array([
    [0.00, 0.58, 0.66, 0.05, 0.74, 0.06], [0.30, 0.33, 0.56, 0.28, 0.86, 0.34], [0.70, 0.17, 0.47, 0.44, 0.95, 0.52],
    [1.20, 0.06, 0.36, 0.55, 1.00, 0.62], [1.80, 0.01, 0.27, 0.60, 1.00, 0.66], [2.50, 0.00, 0.225, 0.60, 1.00, 0.66],
    [3.449, 0.00, 0.218, 0.60, 1.00, 0.64], [3.451, 0.085, 0.303, 0.58, 0.95, 0.60], [4.20, 0.190, 0.385, 0.46, 0.84, 0.44],
    [5.00, 0.296, 0.44, 0.30, 0.80, 0.28], [5.95, 0.421, 0.48, 0.12, 0.80, 0.14]])

ROOF = np.array([[1.25, 1.02], [2.35, 1.55], [3.10, 1.55], [3.75, 1.32], [4.35, 0.98], [4.55, 0.90], [5.00, 0.86]])  # x, z of the cabin top
FLOOR_Z, WALL = 0.32, 0.05                       # top of the flat floor, structure and lining thickness
BULKHEADS = (1.0, 2.3, 3.45, 4.4)                # the first and last are full walls, the others stop at the watertight floor
FOAM_SHARE = 0.6                                 # closed-cell foam behind the last bulkhead: this share still floats when holed

AIRCRAFT = Aircraft("X1 baseline B1", MTOW, S, SPAN, sum(drag_area(ARCH, S, MTOW).values()), R916IS,
                    Propeller(PROP_D, True, ARCH.prop_install), 1.55, ARCH.cl_to, ARCH.cl_ld, 0.80, 0.025, 0.070,
                    ARCH.f_gear_down, 0.95, TAIL_X - 3.2, Hull(1.20, 20), ARCH.tyre)
GROWTH = 1.08
PARTS = empty_mass(ARCH, S, DESIGN_MASS, R916IS.p_to, 2, FUEL_CAPACITY_L, R916IS.m_inst)
EMPTY = GROWTH * sum(PARTS.values())

# component: (x, z) of its centre of mass
POSITIONS = dict(wing=(WING_LE + 0.40 * CHORD, WING_Z), tail=(TAIL_X + 0.1, 1.60), body=(3.45, 0.62),
                 gear=(2.93, 0.38), propulsion=(4.00, 1.78), propeller=(PROP_X, PROP_Z), fuel_system=(3.1, 0.5),
                 controls=(3.8, 1.0), electrical_avionics=(0.95, 0.75), cabin=(2.3, 0.85), parachute=(2.9, 1.45),
                 finish_and_marine=(2.8, 0.6), layout_specific=(3.55, 0.33))  # side floats 14 kg, big wheels and arms 30 kg, foam and seals 15 kg, shoe 8 kg


def centre_of_mass(crew=180.0, bags=40.0, fuel=83.0, bow=0.0, asleep=0.0) -> tuple[float, float, float]:
    items = [(GROWTH * PARTS[k], *POSITIONS[k]) for k in PARTS]
    items += [(crew, SEAT_X, 0.66), (bags, 3.15, 0.85), (fuel, 2.97, 0.21), (bow, 0.45, 0.45), (asleep, 3.0, 0.55)]
    m = sum(i[0] for i in items)
    return m, sum(i[0] * i[1] for i in items) / m, sum(i[0] * i[2] for i in items) / m


# crew, bags, fuel, water ballast in the bow, people lying down behind the seats (kg)
LOADINGS = {"two people, bags, full fuel": (180, 40, 83), "two people, bags, reserve fuel": (180, 40, 12),
            "two heavy, no bags": (200, 0, 89), "solo 60 kg, reserve fuel": (60, 0, 12),
            "solo 60 kg, 15 kg bow ballast": (60, 0, 12, 15), "solo 90 kg, bags, full fuel": (90, 40, 89),
            "parked, two asleep in the back": (0, 20, 12, 0, 180), "parked, nobody aboard": (0, 0, 12)}


def neutral_point() -> float:
    """Stick-fixed neutral point as a fraction of chord, with a hull destabilising allowance."""
    a_w, a_t = (2 * math.pi * ar / (2 + math.sqrt(4 + ar * ar)) for ar in (SPAN**2 / S, 3.6))
    volume = S_H * (TAIL_X - (WING_LE + 0.25 * CHORD)) / (S * CHORD)
    downwash = 2 * a_w / (math.pi * SPAN**2 / S)
    return 0.25 + 0.95 * volume * (a_t / a_w) * (1 - downwash) - 0.08


def static_margin(x_cg: float) -> float:
    return neutral_point() - (x_cg - WING_LE) / CHORD


# ------------------------------------------------------------------ hydrostatics
def _clip(poly, ny, nz, d):
    """Part of a cross-section polygon with ny*y + nz*z <= d."""
    out = []
    for (y1, z1), (y2, z2) in zip(poly, poly[1:] + poly[:1]):
        a, b = ny * y1 + nz * z1 - d, ny * y2 + nz * z2 - d
        if a <= 0:
            out.append((y1, z1))
        if a * b < 0:
            t = a / (a - b)
            out.append((y1 + t * (y2 - y1), z1 + t * (z2 - z1)))
    return out


def _area(poly):
    if len(poly) < 3:
        return 0.0, 0.0, 0.0
    y, z = np.array(poly).T
    c = y * np.roll(z, -1) - np.roll(y, -1) * z
    a = c.sum() / 2
    if abs(a) < 1e-9:
        return 0.0, 0.0, 0.0
    return abs(a), ((y + np.roll(y, -1)) * c).sum() / (6 * a), ((z + np.roll(z, -1)) * c).sum() / (6 * a)


def _sections(x, sponsons=True, top=SILL_Z):
    zk, zc, yc, zd, yd = (np.interp(x, HULL[:, 0], HULL[:, i]) for i in range(1, 6))
    zt = min(zd, top)
    yt = yc + (yd - yc) * (zt - zc) / (zd - zc)
    polys = [[(0, zk), (yc, zc), (yt, zt), (-yt, zt), (-yc, zc)]]
    sp = SPONSON
    if sponsons and sp["x0"] < x < sp["x1"]:
        u = (x - sp["x0"]) / (sp["x1"] - sp["x0"])
        k = min(1.0, 4.0 * u, 3.0 * (1 - u))          # rounded nose, tapered tail
        lift = 0.10 * (1 - min(1.0, 2.5 * u))         # nose raised to plane over spray
        y1 = sp["y0"] + k * (sp["y1"] - sp["y0"]) - sum(w for a, b, w in WHEEL_SLOTS if a < x < b)
        y1 = max(y1, sp["y0"] + 0.02)
        for sgn in (1, -1):
            polys.append([(sgn * sp["y0"], sp["z_in"] + lift), (sgn * y1, sp["z_out"] + lift), (sgn * y1, sp["z_top"]),
                          (sgn * sp["y0"], sp["z_top"])])
    return polys


def immersed(draft, trim=0.0, heel=0.0, sponsons=True, x_ref=3.2, n=140, flooded=()):
    """Displaced volume (m3) and its centroid for a waterplane at z=draft at x_ref.

    flooded: (x0, x1) or (x0, x1, "below" or "above" the watertight floor): parts of the hull open to the sea; they give no buoyancy, but the side floats and the foam in the tail do."""
    xs = np.linspace(0.0, 5.95, n)
    vol, mx, my, mz = 0.0, 0.0, 0.0, 0.0
    dx = xs[1] - xs[0]
    for x in xs:
        d = draft + (x - x_ref) * math.tan(trim)
        polys = _sections(x, sponsons)
        wet = [f for f in flooded if f[0] <= x <= f[1]]
        parts = [(poly, 1.0) for poly in polys]
        if wet:
            foam = FOAM_SHARE if x > BULKHEADS[-1] else 0.0
            below, above = _clip(polys[0], 0, 1, FLOOR_Z), _clip(polys[0], 0, -1, -FLOOR_Z)
            lost = {f[2] if len(f) > 2 else "all" for f in wet}
            parts[0:1] = [(below, foam if lost & {"all", "below"} else 1.0), (above, foam if lost & {"all", "above"} else 1.0)]
        for poly, share in parts:
            a, y, z = _area(_clip(poly, -math.sin(heel), math.cos(heel), d * math.cos(heel)))
            a *= share
            vol, mx, my, mz = vol + a * dx, mx + a * dx * x, my + a * dx * y, mz + a * dx * z
    return vol, mx / max(vol, 1e-9), my / max(vol, 1e-9), mz / max(vol, 1e-9)


def float_level(m, x_cg, heel=0.0, sponsons=True, flooded=()):
    """Draft and trim at which weight and buoyancy balance (positive trim = bow up)."""
    draft, trim = 0.40, 0.0
    for _ in range(25):
        v, xb, _, _ = immersed(draft, trim, heel, sponsons, flooded=flooded)
        r = np.array([v - m / 1000, (xb - x_cg) * v])
        if abs(r[0]) < 1e-4 and abs(r[1]) < 1e-4:
            break
        v1, x1, _, _ = immersed(draft + 1e-3, trim, heel, sponsons, flooded=flooded)
        v2, x2, _, _ = immersed(draft, trim + 1e-3, heel, sponsons, flooded=flooded)
        j = np.array([[(v1 - v) / 1e-3, (v2 - v) / 1e-3],
                      [((x1 - x_cg) * v1 - r[1]) / 1e-3, ((x2 - x_cg) * v2 - r[1]) / 1e-3]])
        step = np.linalg.solve(j, r)
        draft -= float(np.clip(step[0], -0.05, 0.05))
        trim -= float(np.clip(step[1], -0.03, 0.03))
    return draft, trim


def righting_arm(m, x_cg, z_cg, heel_deg, sponsons=True, flooded=()):
    """GZ (m): positive values push the aircraft upright."""
    h = math.radians(heel_deg)
    d, t = float_level(m, x_cg, h, sponsons, flooded)
    _, _, yb, zb = immersed(d, t, h, sponsons, flooded=flooded)
    return (yb * math.cos(h) + (zb - z_cg) * math.sin(h))


def flood_cases():
    """Draft, trim, door sill above the water and the smallest righting arm (5 to 15 degrees of heel) with parts open to the sea."""
    b1, b2, b3, b4 = BULKHEADS
    bow, tail, cabin = (0, b1), (b4, HULL[-1, 0]), (b1, b4, "above")
    front, tank, rear = (b1, b2, "below"), (b2, b3, "below"), (b3, b4, "below")
    cases = {"intact": (), "bow": (bow,), "front bay": (front,), "tank bay": (tank,), "rear bay": (rear,), "tail": (tail,), "cabin": (cabin,),
             "bow and front bay": (bow, front), "front and tank bays": (front, tank), "tank and rear bays": (tank, rear), "rear bay and tail": (rear, tail),
             "cabin and bow": (cabin, bow), "cabin and front bay": (cabin, front), "cabin and tank bay": (cabin, tank),
             "cabin and rear bay": (cabin, rear), "cabin and tail": (cabin, tail),
             "floor not watertight: cabin and all bays": ((b1, b4),)}
    m, x, z = centre_of_mass()
    out = {}
    for name, flooded in cases.items():
        d, t = float_level(m, x, flooded=flooded)
        floats = abs(immersed(d, t, flooded=flooded)[0] - m / 1000) < 2e-3 and abs(t) < math.radians(25)
        sill = min(SILL_Z - (d + (q - 3.2) * math.tan(t)) for q in (1.3, 3.4))
        out[name] = dict(floats=floats, draft=d, trim_deg=math.degrees(t), sill_above_water=sill,
                         righting_mm=1000 * min(righting_arm(m, x, z, h, flooded=flooded) for h in (5, 10, 15))) if floats else dict(floats=False)
    return out


def trapped_water(litres, loading="solo 60 kg, reserve fuel", x=5.0):
    """What unnoticed water behind the last bulkhead does to the balance."""
    m, x_cg, _ = centre_of_mass(*LOADINGS[loading])
    wet = (m * x_cg + litres * x) / (m + litres)
    return dict(litres=litres, loading=loading, shift_cm=100 * (wet - x_cg), margin_dry=static_margin(x_cg), margin_wet=static_margin(wet))


def tail_volume():
    """Volume (m3) of the closed bay behind the last bulkhead, up to deck level."""
    xs = np.linspace(BULKHEADS[-1], HULL[-1, 0], 60)
    return float(sum(_area(_sections(x, False, top=2.0)[0])[0] for x in xs) * (xs[1] - xs[0]))


# ------------------------------------------------------------------ cabin
def inside_width(x, z):
    """Clear width (m) between the linings at station x and height z."""
    zk, zc, yc, zd, yd = (float(np.interp(x, HULL[:, 0], HULL[:, i])) for i in range(1, 6))
    roof = float(np.interp(x, ROOF[:, 0], ROOF[:, 1]))
    if z <= zk or z >= roof:
        return 0.0
    if z < zc:
        half = yc * (z - zk) / (zc - zk)
    elif z < zd:
        half = yc + (yd - yc) * (z - zc) / (zd - zc)
    else:
        half = yd - (yd - 0.45) * (z - zd) / max(0.01, roof - zd)
    return max(0.0, 2 * (half - WALL))


def cabin_space(head_x=2.12, length=1.95):
    """Sleeping floor with the seats slid forward and folded, feet towards the tail, and cargo volume behind the seats."""
    lie = FLOOR_Z + 0.18                                    # shoulder height above a thin mattress
    roof = lambda x: float(np.interp(x, ROOF[:, 0], ROOF[:, 1])) - WALL
    feet = head_x + length
    xs, vol = np.linspace(2.65, 4.2, 60), 0.0
    for x in xs:
        zs = np.linspace(FLOOR_Z, min(1.0, roof(x)), 30)
        vol += np.trapezoid([inside_width(x, z) for z in zs], zs) * (xs[1] - xs[0])
    return dict(head_x=head_x, feet_x=feet, length=length, width_shoulders=inside_width(head_x + 0.45, lie),
                width_feet=inside_width(feet, lie), headroom_head=roof(head_x + 0.1) - FLOOR_Z,
                headroom_feet=roof(feet) - FLOOR_Z, cargo_litres=1000 * vol)


# ------------------------------------------------------------------ pitch authority
def pitch_checks(x_cg, z_cg, m=MTOW):
    """Full power against full-aft stick, and the pitch change when the engine stops."""
    t0 = thrust(R916IS.p_to * 1000, 0.5, RHO0, AIRCRAFT.prop)
    q_slip = t0 / AIRCRAFT.prop.area
    wet = min(1.0, PROP_D * 0.80 / 3.5)                    # tailplane span inside the slipstream
    tail_down = q_slip * wet * S_H * 0.95                  # CL 0.95 with full elevator
    wheelbase = MAIN_X - NOSE_X
    nose_static = m * G * (MAIN_X - x_cg) / wheelbase
    nose_thrust = t0 * (PROP_Z - GROUND_Z) / wheelbase
    nose_relief = tail_down * (TAIL_X - MAIN_X) / wheelbase
    v = 1.3 * stall_speed(AIRCRAFT, AIRCRAFT.cl_to)
    t = thrust(R916IS.p_to * 1000, v, RHO0, AIRCRAFT.prop)
    dcm = t * (PROP_Z - z_cg) / (0.5 * RHO0 * v * v * S * CHORD)
    return dict(static_thrust=t0, nose_static=nose_static, nose_full_power=nose_static + nose_thrust,
                nose_full_power_stick_aft=nose_static + nose_thrust - nose_relief, power_loss_dcm=dcm,
                rotation_speed_ratio=rotation_speed(x_cg, z_cg, m) / v)


def rotation_speed(x_cg, z_cg, m=MTOW):
    """Lowest speed (m/s) at which full-aft stick lifts the nosewheel on grass at full power.

    A high thrust line pushes the nose down, so this has to be well below lift-off speed."""
    ac, wet = AIRCRAFT, min(1.0, PROP_D * 0.80 / 3.5) * S_H
    for v in np.arange(2.0, 45.0, 0.25):
        q = 0.5 * RHO0 * v * v
        t, lift = thrust(R916IS.p_to * 1000, v, RHO0, ac.prop), q * S * 0.70
        air = q * (ac.f0 + ac.f_gear + ac.dcd_to * S)
        accel = t - air - 0.05 * max(0.0, m * G - lift)          # = mass x acceleration, acting at the CG
        tail = 0.95 * ((q + t / ac.prop.area) * wet + q * (S_H - wet))
        moment = (-m * G * (MAIN_X - x_cg) - t * (PROP_Z - GROUND_Z) + (accel + air) * (z_cg - GROUND_Z)
                  + lift * (MAIN_X - WING_LE - 0.25 * CHORD) + tail * (TAIL_X - MAIN_X) - 0.10 * q * S * CHORD)
        if moment >= 0:
            return float(v)
    return math.inf
