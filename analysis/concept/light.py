"""The lighter version: carbon-rod wing beams, aluminium struts, smaller savings, and the study of slats. First sizing by hand formulas, to be redone by an engineer.

The wing carries the same loads as in tough.py: 4.4 G at 940 kg, times 1.5 at the breaking load.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from . import land as b2, tough as t
from .core import G, KT, speed_at_power, stall_speed, takeoff

# Bought carbon rods, square, laid side by side. Makers quote 1,900 MPa in compression; a third of that is used here.
ROD_E, ROD_MAX, ROD_RHO = 131e9, 630e6, 1600.0
PLY_RHO = 680.0
# Birch plywood web, grain at 45 degrees. NACA report 344 recommends 2,165 lb/sq in where stiffeners (here ribs) stand 1.5 to 2.5 web heights apart.
PLY_SHEAR = 2165 * 6894.76
PLY_E45 = 8e9                                           # stiffness against buckling, own cautious value
RIB_GAP = 0.33
GLUE = 1.15                                             # glue, end blocks and doublers, as in tough.py
OVERALL = {"front": 0.208, "rear": 0.128}               # beam height with its strips: unchanged, so ribs and skin stay as they are
# rods: number at each edge from the body to 60 cm past the strut, then at the tip. wood: height of the spruce edge strips
BEAMS = {"front": dict(width=0.036, rod=0.004, rods=9, tip_rods=3, wood=0.010, web=0.004, web_out=0.003),
         "rear": dict(width=0.028, rod=0.003, rods=9, tip_rods=4, wood=0.010, web=0.003, web_out=0.002)}
CHANGE_Y = t.STRUT_Y + 0.60


def beam(which: str, rods: float, web: float) -> dict:
    """Section in the form tough.spar expects: stiffness as if all spruce. The thin web counts only for shear."""
    b, h = BEAMS[which], OVERALL[which]
    r, a_rod = ROD_E / t.E_WOOD, rods * b["rod"] ** 2
    hw = h - 2 * b["rod"]
    a_wood = 2 * b["width"] * b["wood"]
    i = 2 * r * a_rod * (h / 2 - b["rod"] / 2) ** 2 + a_wood * (hw / 2 - b["wood"] / 2) ** 2
    ply = web * (hw - b["wood"])
    return dict(h=h, i=i, a=a_wood + 2 * r * a_rod, kg_m=(a_wood * t.WOOD_RHO + ply * PLY_RHO) * GLUE + 2 * a_rod * ROD_RHO * 1.1, wood_top=hw / 2)


def strain_use(sec, moment, push) -> tuple:
    """Used part of the strength in the rods and in the spruce beside them."""
    s = abs(moment) / sec["i"]
    p = push / sec["a"]
    return (s * sec["h"] / 2 + p) * ROD_E / t.E_WOOD / ROD_MAX, s * sec["wood_top"] / t.WOOD_BEND + p / t.WOOD_PUSH


def check(which: str, mass=940.0, n=t.LIMIT_G, fuel=0.0, lost=0) -> dict:
    """lost: rods that came loose at each edge, over the whole length."""
    share = t.SHARE[0 if which == "front" else 1]
    b, y = BEAMS[which], np.linspace(0, t.HALF, 1181)
    dy = y[1] - y[0]
    lift = 0.5 * (1 / t.HALF + 4 / (math.pi * t.HALF) * np.sqrt(np.maximum(0, 1 - (y / t.HALF) ** 2)))
    w = 0.5 * n * t.FACTOR * G * share * (mass * lift - np.where(y > 0.58, t.WING_KG / (t.HALF - 0.58), 0) - np.where((y > 0.606) & (y < 2.11), fuel / 1.504, 0))
    k = y > t.ROOT_PIN
    up = float(np.sum(w[k] * (y[k] - t.ROOT_PIN)) * dy / (t.STRUT_Y - t.ROOT_PIN))
    push = up * (t.STRUT_Y - 0.58) / b2.STRUT_DROP
    out_v = np.cumsum(w[::-1])[::-1] * dy
    out_m = np.cumsum(out_v[::-1])[::-1] * dy
    inside = y < t.STRUT_Y
    shear, mom = out_v - up * inside, out_m - up * np.maximum(0, t.STRUT_Y - y)
    root = beam(which, b["rods"] - lost, b["web"])
    euler = math.pi**2 * t.E_WOOD * root["i"] / (t.STRUT_Y - t.ROOT_PIN) ** 2
    rod = wood = web = 0.0
    kg = 0.0
    for a, v, m in zip(y, shear, mom):
        if a < t.ROOT_PIN:
            continue
        f = max(0.0, (a - CHANGE_Y) / (t.HALF - CHANGE_Y))
        rods = math.ceil(b["rods"] - f * (b["rods"] - b["tip_rods"]) - 1e-9)      # whole rods end one after another
        tw = b["web"] if a < CHANGE_Y else b["web_out"]
        s = beam(which, max(0, rods - lost), tw)
        grow = 1 / max(0.05, 1 - push / euler) if a < t.STRUT_Y else 1.0
        x = strain_use(s, m * grow, push if a < t.STRUT_Y else 0.0)
        rod, wood = max(rod, x[0]), max(wood, x[1])
        d = OVERALL[which] - b["rod"] - b["wood"]
        tau = abs(v) / (d * tw)
        clear = OVERALL[which] - 2 * b["rod"] - 2 * b["wood"]
        crit = (5.35 + 4 * (clear / RIB_GAP) ** 2) * math.pi**2 * PLY_E45 / (12 * 0.91) * (tw / clear) ** 2
        web = max(web, tau / PLY_SHEAR, tau / crit)
        kg += s["kg_m"] * dy
    old_g = t.FRONT if which == "front" else t.REAR_NEW
    old = 0.0
    for a in y[k]:
        f = max(0.0, (a - CHANGE_Y) / (t.HALF - CHANGE_Y))
        tip = t.section(**{**old_g, "cap": t.TIP[0 if which == "front" else 1]})["kg_m"]
        old += ((1 - f) * t.section(**old_g)["kg_m"] + f * tip) * dy
    old += 2 * old_g["width"] * t.STRIPS["carbon"][0] * t.STRIP["carbon"][2] * t.STRIP_L
    old_i = t.section(**old_g, strip=t.STRIPS["carbon"][0], kind="carbon")["i"]
    return dict(rods=rod, wood=wood, web=web, kg_pair=2 * kg, old_pair=2 * old, stiff=root["i"] / old_i, buckle=push / euler)


# Aluminium lift struts, 6061-T6 tubes. Rear one sees 0.35 / 0.90 of the front load.
ALU_E, ALU_RHO, ALU_BREAK = 69e9, 2700.0, 290e6
STRUTS = {"front": (0.0508, 0.00165), "rear": (0.0381, 0.00165)}     # 2 and 1.5 inch, wall 0.065 inch


def struts() -> dict:
    down, up = 0.4 * t.LIMIT_G, t.LIMIT_G
    out, new = {}, 0.0
    length = math.hypot(b2.STRUT_DROP, t.STRUT_Y - 0.58)
    for (name, (d, wall)), share in zip(STRUTS.items(), t.SHARE):
        i = math.pi / 64 * (d**4 - (d - 2 * wall) ** 4)
        area = math.pi / 4 * (d**2 - (d - 2 * wall) ** 2)
        push = 1000 * t.spar(940, down, share, t.section(**t.FRONT), strut_y=t.STRUT_Y)["pull_kn"]
        pull = 1000 * t.spar(940, up, share, t.section(**t.FRONT), strut_y=t.STRUT_Y)["pull_kn"]
        hole = area - 2 * 0.0102 * wall                  # a 10 mm bolt goes through both walls, with a riveted inner sleeve of the same thickness
        out[name] = dict(d=1000 * d, wall=1000 * wall, buckle=push / (math.pi**2 * ALU_E * i / (length / 2) ** 2), pull=pull / hole / ALU_BREAK, kg_m=area * ALU_RHO)
        new += 2 * area * ALU_RHO * length
    steel = 4 * length * math.pi / 4 * (0.044**2 - 0.042**2) * 7850
    return dict(**out, tubes_new=new, tubes_old=steel, length=length)


def strut_drag() -> dict:
    """Drag area of the struts, m2. Bare tubes have a drag of about 1.1 times their front area, teardrops of three widths about 0.085; small ones 0.15. Rounded textbook values."""
    big, small = 4 * 2.95 * 0.047, 4 * 0.57 * 0.019
    return dict(bare=1.1 * (big + small), tails=0.085 * big + 0.15 * small, counted=0.040 + t.STRUT_DRAG)


# ---------------------------------------------------------------- slats and turbo
# NACA report 427, Clark Y wing: slot at the nose, flap down 45 degrees: lift 1.950 -> 2.182, but at 19 instead of 12 degrees. Flap up: 1.291 -> 1.772. Smallest drag 0.0152 -> 0.0240.
SLOT_LIFT_FLAP, SLOT_LIFT_CLEAN, SLOT_DRAG = 2.182 / 1.950, 1.772 - 1.291, 0.0240 - 0.0152
SLAT_SPAN = 0.90                                        # part of the wing span with slats
SLAT_KG = dict(fixed=10.0, moving=15.0)                 # CH 750 owners weigh 14 lb for 9 m of span; brackets, longer chord and span added. Moving ones: own guess
GROUND_CL = 0.16                                        # extra take-off lift that the 12.7 degree parked angle lets the wing reach: generous own estimate
TURBO_HP, TURBO_KG = 190, 28.0                          # small turbo that adds power for take-off, with pipes and cooling: own first estimate


def slatted(ac, kind="fixed", tall=False):
    """The aircraft with slats. tall: legs so long that the wing reaches its best angle on the ground."""
    extra = SLOT_DRAG * ac.s * SLAT_SPAN * (1.0 if kind == "fixed" else 0.15)
    gain = SLAT_SPAN * (SLOT_LIFT_CLEAN + 1.950 * (SLOT_LIFT_FLAP - 1)) / 2 if tall else GROUND_CL
    return replace(ac, f0=ac.f0 + extra, cl_to=ac.cl_to + gain, cl_ld=ac.cl_ld * (1 + SLAT_SPAN * (SLOT_LIFT_FLAP - 1)), cl_clean=ac.cl_clean + SLAT_SPAN * SLOT_LIFT_CLEAN)


def slat_study() -> list:
    rows = []
    for name, ac, kg in (("No slats", t.BASE, 0.0), ("Fixed slats", slatted(t.BASE), SLAT_KG["fixed"]), ("Fixed slats and longer legs", slatted(t.BASE, tall=True), SLAT_KG["fixed"] + 4), ("Slats that slide out by themselves", slatted(t.BASE, "moving"), SLAT_KG["moving"])):
        empty = t.BASE_EMPTY + kg
        pair = empty + 140 + 0.72 * 60
        rows.append(dict(name=name, kg=kg, stall=stall_speed(ac, ac.cl_ld) / KT, full=takeoff(ac)["run"] / 0.3048, pair=takeoff(ac, m=pair)["run"] / 0.3048, fast=speed_at_power(ac, 0.75 * ac.engine.p_mc, 2440, 0.95 * t.FULL) / KT,
                         nm=t.plus.range_nm(ac, empty, b2.TANK_L, 180)[1]))
    return rows


LOADS = (("Full weight, 980 kg", None), ("Two people, no bags, 60 L", 140 + 0.72 * 60), ("Tall pilot alone, 40 L", 90 + 0.72 * 40), ("Light pilot alone, 25 L", 50 + 0.72 * 25))


def short_runs() -> list:
    """Take-off runs on short grass at sea level, in feet."""
    rows = []
    turbo = lambda a: replace(a, engine=replace(a.engine, p_to=0.7457 * TURBO_HP))
    wing, s = slatted(t.BASE), SLAT_KG["fixed"]
    for name, load in LOADS:
        m = lambda extra: t.FULL if load is None else t.BASE_EMPTY + load + extra
        run = lambda a, kg, **k: takeoff(a, m=m(kg), **k)["run"] / 0.3048
        rows.append(dict(name=name, before=run(t.BASE, 0.0 if load is None else -t.b2.GROWTH * sum(k for _, k in t.LIGHTER)), now=run(t.BASE, 0), wind=run(t.BASE, 0, headwind=10 * KT), turbo=run(turbo(t.BASE), TURBO_KG), turbo_wind=run(turbo(t.BASE), TURBO_KG, headwind=10 * KT),
                         slats=run(wing, s), both=run(turbo(wing), s + TURBO_KG), best=run(turbo(wing), s + TURBO_KG, headwind=10 * KT, k_lof=1.0)))
    return rows


def study() -> dict:
    return dict(front=check("front"), rear=check("rear"), front_long=check("front", t.LONG_MASS, t.long_g(), t.TANK_KG), struts=struts(), strut_drag=strut_drag(), slats=slat_study(), runs=short_runs())
