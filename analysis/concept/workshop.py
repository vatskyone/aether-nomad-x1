"""Dimensions and target values for the first things to build: cabin mock-up and scale models."""
from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np

from . import baseline as b
from .core import CL_PLANING, G, KT, MU, RHO0, rolling_friction, stall_speed, takeoff, thrust, water_resistance

CABIN_STATIONS = (1.25, 1.75, 2.35, 3.10, 3.75, 4.35)
ROOF_WIDTH = 0.80  # inside, constant along the cabin


def cabin_frames() -> list[dict]:
    """Inside shape of the cabin, measured from the top of the flat floor. Metres."""
    out = []
    for i, x in enumerate(CABIN_STATIONS, 1):
        deck = float(np.interp(x, b.HULL[:, 0], b.HULL[:, 4]))
        roof = float(np.interp(x, b.ROOF[:, 0], b.ROOF[:, 1])) - b.WALL - b.FLOOR_Z
        side = min(deck - b.FLOOR_Z, roof)
        out.append(dict(frame=i, from_first_frame=x - CABIN_STATIONS[0], floor_width=b.inside_width(x, b.FLOOR_Z + 0.001),
                        side_height=side, width_at_side_height=b.inside_width(x, b.FLOOR_Z + side - 0.001), roof_height=roof,
                        roof_width=min(ROOF_WIDTH, b.inside_width(x, b.FLOOR_Z + side - 0.001))))
    return out


def model_frames(scale: float = 4.0) -> list[dict]:
    """Outside shape of the hull for a scale model. Millimetres, heights from the lowest point of the keel."""
    names = ("from_nose", "keel_height", "chine_height", "chine_half_width", "deck_height", "deck_half_width")
    rows = [dict(zip(names, 1000 * r / scale)) for r in b.HULL]
    for r in rows:
        r["roof_height"] = 1000 / scale * float(np.interp(r["from_nose"] * scale / 1000, b.ROOF[:, 0], b.ROOF[:, 1], left=0, right=0))
    return rows


def model_targets(scale: float = 4.0) -> dict:
    """What a correctly built and loaded model should do. Forces scale with length cubed, speeds with its square root."""
    ac, m, s3, s1 = b.AIRCRAFT, b.MTOW, scale**3, math.sqrt(scale)
    v_lof = takeoff(ac, "water")["v_lof"]
    tow = []
    for v in np.arange(2.0, v_lof, 1.0):
        lift = 0.5 * RHO0 * v * v * ac.s * CL_PLANING
        with_wing = water_resistance(ac, max(0.0, m * G - lift), v, m)
        tow.append(dict(speed=v / s1, pull_n=with_wing / s3, thrust_n=thrust(1000 * ac.engine.p_to, v, RHO0, ac.prop) / s3))
    floats = {}
    for name, load in b.LOADINGS.items():
        mm, x, z = b.centre_of_mass(*load)
        d, t = b.float_level(mm, x)
        floats[name] = dict(mass=mm / s3, cg_from_nose_mm=1000 * x / scale, cg_height_mm=1000 * z / scale, draft_mm=1000 * d / scale, trim_deg=math.degrees(t))
    return dict(scale=scale, mass=m / s3, length=b.LENGTH / scale, span=b.SPAN / scale, chord_mm=1000 * b.CHORD / scale, prop_mm=1000 * b.PROP_D / scale,
                tail_area=b.S_H / scale**2, fin_area=b.S_V / scale**2, static_thrust_n=thrust(1000 * ac.engine.p_to, 0.5, RHO0, ac.prop) / s3,
                stall=stall_speed(ac, ac.cl_ld) / s1, stall_kt=stall_speed(ac, ac.cl_ld) / KT / s1, liftoff=v_lof / s1,
                peak_pull=max(tow, key=lambda r: r["pull_n"]), tow=tow, floats=floats)


def panel_test(support=0.25, width=0.30, block=0.10) -> dict:
    """Load on a small hull panel that bends it as much as the water does in a hard landing.

    Local bottom pressure from the older US seaplane rule, 14 CFR 23.533(b), with a station factor of 1."""
    chine = np.interp(2.5, b.HULL[:, 0], b.HULL[:, 2]), np.interp(2.5, b.HULL[:, 0], b.HULL[:, 3])
    v = stall_speed(b.AIRCRAFT, b.AIRCRAFT.cl_to) / KT
    keel = 0.00213 * v**2 / (chine[0] / chine[1]) * 6894.757
    load = keel * support**2 / 8 * width / (support / 4 - block / 8) / G
    return dict(keel_pressure_kpa=keel / 1000, chine_pressure_kpa=0.75 * keel / 1000, hold_kg=load, break_kg=1.5 * load,
                support=support, width=width, block=block)


def pull_tests() -> dict:
    """Pull needed to keep a loaded trolley or board moving, kg per 100 kg of load, as the model assumes."""
    tyres = {name: {s: 100 * rolling_friction(s, t, b.MTOW) for s in ("short grass", "firm sand", "soft wet ground", "soft sand")}
             for name, t in (("small", (0.50, 0.20)), ("big", b.MAIN_TYRE))}
    return dict(tyres=tyres, shoe={s: 100 * MU[s] for s in ("dry snow on hull", "wet snow on hull")})


def write(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows, unit in (("cabin-frames.csv", cabin_frames(), 0.001), ("quarter-scale-hull.csv", model_frames(4.0), 1.0)):
        with open(folder / name, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow([k if k == "frame" else f"{k}_mm" for k in rows[0]])
            for r in rows:
                w.writerow([v if k == "frame" else round(v / unit) for k, v in r.items()])
