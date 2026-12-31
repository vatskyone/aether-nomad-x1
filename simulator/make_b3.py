"""Turns the detailed 3D model of B3 into model.js for the simulator: python3 make_b3.py MESH.npz SEEN.npy

MESH.npz: v (triangles in mm, x aft from the nose, y right, z up), I (part number of each triangle), u (part names).
SEEN.npy: 0 for triangles nobody can see from outside or from the seats. Those are left out, the rest is reduced by reduce.c.
The mesh must be in the position of the drawing: level (tail_low 0), the tail wheel down with its spring at full length
(tail_lock 0, tail_bump 0) and its two doors shut (cover 0). The simulator turns the parts from there. check() stops if they are not.
Only a picture of the concept. Not a drawing to build from. B3 and B3 Plus look the same from outside and inside, so they share it.
"""
import base64
import ctypes
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MATT, CLOTH, PAINT, METAL, GLOSSY = 0, 10, 110, 170, 220          # how much a surface shines, 0 to 255
WHITE, DARK, BLACK, RED = "dcd8cf", "2d2e30", "242527", "d3151b"          # light warm grey, two charcoals and red, after the owner's first picture
STEEL, TUBE, ALU = "a9b0b5", "6f7a80", "b8bcc0"
# pattern of the part name: colour, shine, tolerance in mm
LOOK = [
    (r"door_pins", RED, PAINT, .6), (r"cowl_flap$", DARK, PAINT, 1.0), (r"cowl_flap_cable", ALU, METAL, .5),
    (r"glass_|windscreen|side_window|door_glass", "5f6b70", GLOSSY, .8),
    (r"aileron_tip|elevator_tip|tail_tips|tip_bow|wing_nose|wing_fins|antenna$|rear_scoop|fin_front|strut|helper_struts|tail_braces|cowl_top", BLACK, PAINT, 1.0),
    (r"body_low|cowl_low|door_sill|wing_bottom_dark|wing_top_dark|tail_cover|rudder_low|rudder_cap|side_mark_dark|step_fairing", DARK, PAINT, 1.0),
    (r"body_line|fin_red_line|prop_tip|side_mark$|wing_band|rudder$|extinguisher|first_aid|beacon|floor_drain|door_catch", RED, PAINT, .8), (r"spring", RED, PAINT, 1.4),
    (r"body$|body_rear|cowl$|fin$|tailplane$|door_lower|door_upper|flap_[lr]|aileron_[lr]|aileron_tab_[lr]|elevator_[lr]|wing_top|wing_bottom|wing_seam|trim_tab|chine|belly_panel|starlink|radio_window", WHITE, PAINT, 1.0),
    (r"tyre", "2c2d2e", MATT, 2.6), (r"tail_wheel", "2c2d2e", MATT, 1.2), (r"tail_spring", RED, PAINT, 3), (r"tail_link|tail_pin$|tail_pin_lever", "d9a514", PAINT, .6), (r"tail_damper|tail_door_bar|tail_axle|tail_knee|tail_leg_fit", STEEL, METAL, .6), (r"tail_(winch|hook|cable|pin)", TUBE, METAL, .6), (r"rim", "333436", METAL, 1.6), (r"hub", "a9adb0", METAL, 1.6),
    (r"float_bottom|float_bow|float_fin|float_side_fin", DARK, PAINT, 1.2), (r"float_line", RED, PAINT, .8), (r"float_deck|front_legs|rear_legs|float_cross|water_rudder", WHITE, PAINT, 1.0), (r"float_", ALU, METAL, 1.2),
    (r"prop_blades", BLACK, PAINT, 1.2), (r"spinner", BLACK, GLOSSY, 1.2), (r"prop_hub", "8f9498", METAL, 1.4),
    (r"pilot", "5f7f96", CLOTH, 5), (r"passenger", "b98d62", CLOTH, 5),
    (r"screen_frame", BLACK, PAINT, .8), (r"cage|crank_posts", TUBE, PAINT, .8), (r"window_frame|tail_leg|tail_fork|tail_skid|small_brackets", BLACK, PAINT, 1.0),
    (r"exhaust", "a08d7c", METAL, 1.6), (r"arm_|damper|leg_cover|push_tube|pedals|stick_bear|door_quad|hinge_pin", ALU, METAL, 1.2),
    (r"floor$", "c9b48c", MATT, .8), (r"floor_mats|side_pocket|door_pocket|seat_belt|tablet_holder", "2f3438", MATT, .8), (r"wall_foam", "8d9298", MATT, .8), (r"roof_lining", "a9adb0", MATT, .8),
    (r"panel$", "4a4d50", CLOTH, .3), (r"round_dials|flight_screen|tablet|backup_instrument|compass|landing_lights|light_bar|work_light$|demist", "232527", PAINT, .4), (r"engine_levers", "3a3f44", METAL, .4), (r"(throttle|propeller|mixture)_lever", ALU, METAL, .3),
    (r"seat_back", "7b838a", CLOTH, 1.2), (r"seat_[lr]", "6d747a", CLOTH, 1.2), (r"locker|seat_drawer|glove_trays", "7a8187", CLOTH, .8), (r"parachute_straps", "d9a21b", MATT, 1.5), (r"parachute", "c23a2c", MATT, 1.5), (r"sleep_pad", "6b7d5c", MATT, 2),
    (r"stick_grip", "2b2b2b", CLOTH, .5), (r"stick_cover", DARK, CLOTH, .8), (r"flap_spring", STEEL, METAL, .8), (r"flap_quadrant", "3a3f44", METAL, .4), (r"stick|flap_", "8d959b", PAINT, .7), (r"fuel_selector", STEEL, METAL, .5), (r"sun_shade", "c9cdd0", CLOTH, 1),
    (r"tip_light_l", "d0241f", GLOSSY, .8), (r"tip_light_r", "1f9d4d", GLOSSY, .8), (r"cabin_lights", "f4efdc", GLOSSY, .8), (r"spar_false", "cfae7a", CLOTH, 3), (r"tail_box", "c9ccc8", PAINT, 1), (r"spar|rib", "cfae7a", CLOTH, 1), (r"fuel_lines|wiring", "b32020", CLOTH, 1.2), (r"", STEEL, METAL, 1.2)]
SKIP = re.compile(r"^(turbo_|tail_door_cord|float_trolley|float_fittings_l|float_feet|rear_float_bolt|rear_extension|(float_.*|front_legs|rear_legs|water_rudder)_l$|bolts_|.*welds|prop_piston|crankshaft|engine|injector|intake|ignition|governor|starter|alternator|spring_l|damper_l|damper_rod_l|arm_l|leg_cover_l|tyre_l|rim_l|hub_l|axle_nut_l|flap_l|aileron_l|aileron_tip_l|elevator_l|elevator_tip_l|trim_tab_l|tail_cover_l|brake_lines|fuel_lines_wing|control_cables|pulleys|aileron_tab_l|aileron_tab_(rod|pin|bolt)|baffle_rubber|cowl_flap_wire|door_pin_guides|door_pin_plates|seat_lock)(?!_lev)")
# group: parts, zero point in mm, box the part must lie in (x0, x1, y0, y1, z0, z1); pieces outside stay with the body. Groups marked 2 are drawn a second time, mirrored.
N = 99999
GROUPS = {
    "wheel": (r"tyre_r|rim_r|hub_r|axle_nut_r", (1680, 1050, 370), (1300, 2060, 880, 1200, 0, 745), 1), "arm": (r"arm_r|leg_cover_r", (1150, 420, 720), (1100, 1860, 200, 1110, 330, 770), 2),
    "damper": (r"damper_r", (1450, 764, 1010), (1370, 1500, 700, 810, 750, 1040), 2), "rod": (r"damper_rod_r", (1468, 764, 585), (1420, 1512, 700, 810, 560, 880), 2), "spring": (r"spring_r.*", (1450, 764, 1010), (0, N, 0, N, 0, N), 2),
    "flap": (r"flap_r", (2879.3, 0, 2145.6), (2800, 3300, 560, 3425, 2100, 2400), 2), "aileron": (r"aileron_r|aileron_tip_r|aileron_tab_r", (2883, 0, 2232), (2800, 3300, 3420, 5900, 2200, 2500), 2),
    "elevator": (r"elevator_r|elevator_tip_r", (6900, 0, 1702), (6890, 7300, 70, 1850, 1600, 1800), 2), "tab": (r"trim_tab_r", (7184, 0, 1702), (7150, 7300, 290, 905, 1600, 1800), 2), "rudder": (r"rudder|rudder_low|rudder_cap|rudder_forks|rudder_horn", (6830, 0, 2400), (6780, 7340, -80, 80, 1390, 3100), 1),
    "tail_leg": (r"tail_leg|tail_leg_fittings|tail_pin|tail_pin_cable|tail_switches|tail_lamp_lead", (5880, 0, 1478), (5800, 6500, -99, 99, 1100, 1520), 1), "tail_fork": (r"tail_fork|tail_axle", (6340, 0, 1217), (6200, 6600, -99, 99, 1000, 1350), 1), "tail_wheel": (r"tail_wheel", (6420, 0, 1084), (6200, 6600, -99, 99, 900, 1350), 1),
    "tail_link": (r"tail_link|tail_hook|tail_knee_bolt", (6290, 0, 1255), (6100, 6400, -99, 99, 1100, 1500), 1), "tail_damper": (r"tail_damper|tail_damper_bolt", (6120, 0, 1600), (6000, 6400, -99, 99, 1200, 1700), 1), "tail_rod": (r"tail_damper_rod", (6120, 0, 1600), (6000, 6400, -99, 99, 1200, 1700), 1),
    "tail_spring": (r"tail_spring.*", (6120, 0, 1600), (6000, 6400, -99, 99, 1200, 1700), 1), "cover": (r"tail_cover_r", (6100, 60, 1310), (0, N, 0, N, 0, N), 2),
    "floats": (r"float_(bottom|line|deck|bow|fittings|side_fin)_r|(front|rear)_legs_r", (2475, 0, 0), (-N, N, -N, N, -N, N), 2), "float_mid": (r"float_(cross_tubes|wires|fin)", (2475, 0, 0), (-N, N, -N, N, -N, N), 1), "water_rudder": (r"water_rudder_r", (4700, 1050, 160), (-N, N, -N, N, -N, N), 2),
    "propeller": (r"prop_blades.*|prop_tip.*|prop_hub", (180, 0, 1330), (-N, N, -N, N, -N, N), 1), "spinner": (r"spinner", (180, 0, 1330), (-N, N, -N, N, -N, N), 1),
    "stick": (r"stick_(base|upper|grip)_r", (1850, 270, 866), (-N, N, -N, N, -N, N), 1), "stick_l": (r"stick_(base|upper|grip)_l", (1850, -270, 866), (-N, N, -N, N, -N, N), 1), "pedal_r": (r"pedals_right", (1226, 0, 866), (-N, N, -N, N, -N, N), 1), "pedal_l": (r"pedals_left", (1186, 0, 866), (-N, N, -N, N, -N, N), 1),
    "flap_handle": (r"flap_handle", (2260, 0, 2052), (-N, N, -N, N, -N, N), 1), "throttle": (r"throttle_lever", (2070, 0, 985), (-N, N, -N, N, -N, N), 1),
    "people": (r"pilot|passenger", (0, 0, 0), (-N, N, -N, N, -N, N), 1), "glass": (r"windscreen|side_window_[lr]|door_glass.*", (0, 0, 0), (-N, N, -N, N, -N, N), 1)}
BOARD = np.array([.99727, 0, .07387])                                              # the dashboard leans; its live faces are drawn by the simulator


PAINTED = ["body", "body_low", "body_line", "body_rear", "cowl", "cowl_low", "cowl_top", "screen_frame", "side_mark", "fin", "fin_front", "rudder", "rudder_low", "rudder_cap", "fin_red_line", "door_lower_r", "door_lower_l", "door_sill_r",
           "wing_top_r", "wing_top_l", "wing_nose_r", "wing_nose_l", "wing_band_r", "wing_band_l", "elevator_l", "elevator_r"]


def look(name):
    return next((c, s, t) for p, c, s, t in LOOK if re.match(p, name))


def tint(name, centre, normal, base):
    """Colours of the small things inside one part, by where they sit."""
    colour = np.full(len(centre), base, dtype=object)
    x, y, z = centre.T
    if name == "panel":
        out = (centre - [1492.889, 0, 1372]) @ BOARD
        row = np.abs(z - 1372) < 25
        colour[row & (out > .8) & (((y > -387) & (y < -111)) | ((y > 159) & (y < 409)))] = "232527"
        for k in range(9):
            m = -370 + 30 * k
            colour[row & (out > 2) & (np.abs(y - m) < 10)] = "55595d"
            colour[row & (out > 2.4) & (np.abs(y - m) < 6.5) & (z > 1372.5)] = "d9d6cc" if k else "c8221c"
        for m, c in ((92, "d9822b"), (134, "5aa0d8")):
            colour[row & (np.abs(y - m) < 14) & (out > .5)] = c
        for k in range(7):
            colour[row & (np.abs(y - 178 - 25 * k) < 7) & (out > 2)] = "e8e5de"
        colour[(z > 1596)] = "26282a"
    if name == "engine_levers":
        colour[(z > 1024) & (z < 1040) & (x > 2055) & (x < 2075)] = "e8731c"
        for m, c in ((-488, "242527"), (-506, "2456a6"), (-524, "c8221c")):
            colour[(x < 2027) & (np.abs(y - m) < 7) & (z > 960)] = c
    if name == "throttle_lever":
        colour[z > 1067] = "1b1c1e"
        colour[(z > 1067) & (y > -480)] = "e8731c"
    if name == "propeller_lever":
        colour[z > 1060] = "2456a6"
    if name == "mixture_lever":
        colour[z > 1060] = "c8221c"
    if name == "flap_handle":
        along = -((x - 2260) + (z - 2052)) / 2 ** .5
        colour[along > 238] = "242527"
        colour[along > 353.5] = RED
    if name.startswith("stick_grip"):
        top = (x - 2015.4) * .21 + (z - 1438) * .978
        side = y - np.sign(y.mean()) * 270
        colour[(top > .5) & (side > -3)] = "e8731c"
        colour[(top > .5) & (side < -3)] = RED
    if name == "fuel_selector":
        colour[(z > 848)] = "d0241f"
        colour[(z > 844) & (z < 848)] = "e8e5de"
    if name in ("pilot", "passenger"):
        colour[z > 1700 if name == "pilot" else z > 1630] = "c99a78"
        colour[z > 1880 if name == "pilot" else z > 1810] = "4a3526"
        colour[(z < 1130)] = "3f4a5a" if name == "pilot" else "55606b"
    if name.startswith("prop_blades"):
        colour[np.hypot(y, z - 1330) > 905] = RED
    return colour


def halves(name, tri):
    """The tail wheel is one part in the drawing: its rubber and its rim are painted apart. The rim is the metal of the main hubs."""
    if name != "tail_wheel":
        return [(tri, *look(name)[:2])]
    zero = GROUPS["tail_wheel"][1]
    rim = np.hypot(tri[..., 0] - zero[0], tri[..., 2] - zero[2]).max(1) < 59.2
    return [(tri[~rim], *look(name)[:2]), (tri[rim], "a9adb0", METAL)]


def check(groups):
    """What turns must sit on its axle, or it swings round it. groups: points of each group, in mm from its zero point."""
    for group, flat in {"wheel": (0, 2), "tail_wheel": (0, 2), "spinner": (1, 2), "propeller": (1, 2)}.items():
        off = np.abs((groups[group].min(0) + groups[group].max(0)) / 2)[list(flat)].max()
        assert off < 2, f"{group} is {off:.0f} mm off its axle: is the mesh in the position of the drawing?"


def one(job):
    lib = ctypes.CDLL(job["lib"])
    lib.reduce.restype = ctypes.c_int
    tri = job["tri"].astype(float)
    v, inv = np.unique(np.round(tri.reshape(-1, 3), 2), axis=0, return_inverse=True)
    f = inv.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])].astype(np.int32)
    v, f = np.ascontiguousarray(v), np.ascontiguousarray(f)
    n = lib.reduce(v.ctypes.data_as(ctypes.c_void_p), len(v), f.ctypes.data_as(ctypes.c_void_p), len(f), ctypes.c_double(job["tol"]))
    f = f[:n]
    nor = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    size = np.linalg.norm(nor, axis=1)
    f, nor, size = f[size > 1e-3], nor[size > 1e-3], size[size > 1e-3]
    if not len(f):
        return None
    unit = nor / size[:, None]
    name = job["name"]
    colour = tint(name, v[f].mean(1), unit, job["colour"])
    around = [[] for _ in range(len(v))]
    for i, t in enumerate(f):
        for k in t:
            around[k].append(i)
    limit, seen, rows, index = np.cos(np.radians(40)), {}, [], []
    for i, t in enumerate(f):
        for k in t:
            near = np.array(around[k])
            near = near[unit[near] @ unit[i] > limit]
            m = nor[near].sum(0)
            m = np.round(127 * m / np.linalg.norm(m)).astype(int)
            key = (int(k), *m, colour[i])
            if key not in seen:
                seen[key] = len(rows)
                rows.append((*v[k], *m, colour[i]))
            index.append(seen[key])
    return job["group"], rows, index, job["shine"], name


def main(mesh, seen):
    data, seen = np.load(mesh), np.load(seen)
    tri, part, names = data["v"], data["I"], data["u"].astype(str)
    lib = str(Path(tempfile.mkdtemp()) / "reduce.so")
    subprocess.run(["gcc", "-O3", "-shared", "-fPIC", str(HERE / "reduce.c"), "-o", lib, "-lm"], check=True)
    lost = [n for n in PAINTED if n not in set(names)]
    assert not lost, f"these painted parts are missing in the mesh, so their neighbours would get the wrong colour: {lost}"
    order = np.argsort(part, kind="stable")
    cut = np.searchsorted(part[order], np.arange(len(names) + 1))
    jobs = []
    for k, name in enumerate(names):
        own = order[cut[k]:cut[k + 1]]
        if SKIP.match(name) or not len(own):
            continue
        t, ok = tri[own], seen[own] > 0
        lo, hi = t.min((0, 1)), t.max((0, 1))
        inner = lo[0] > 1240 and hi[0] < 3720 and abs(t[..., 1]).max() < 575 and lo[2] > 785 and hi[2] < 2115 and not re.match(r'chine|belly|door|window|small_br|arm_|leg_c', name)     # drawn when you are close
        if re.match(GROUPS['glass'][0], name):
            ok[:], inner = True, False
        if name.startswith('tail_spring'):          # so finely drawn that the look from outside misses most of it
            ok[:] = True
        corner = np.unique(np.round(t.reshape(-1, 3), 1), axis=0, return_inverse=True)[1].reshape(-1, 3)
        mark = np.zeros(corner.max() + 1, bool)
        mark[corner[ok]] = True
        t = t[ok | mark[corner].all(1)]
        colour, shine, tol = look(name)
        tol *= (1.35 if not inner else 1.6) if tol > .5 else 1.0
        mid = t.mean(1)
        if name in ("round_dials", "flight_screen", "tablet", "backup_instrument"):          # their faces are live
            top = {"round_dials": 7.05, "flight_screen": 9.05, "tablet": 7.05, "backup_instrument": 9.05}[name]
            at = {"round_dials": (1479.729, -428, 1551.007), "flight_screen": (1483.285, -255, 1503.007), "tablet": (1491.314, 305, 1505.613), "backup_instrument": (1479.878, -66, 1549.007)}[name]
            t = t[((t - np.array(at)) @ BOARD).max(1) < top]
            mid = t.mean(1)
        rest = np.ones(len(t), bool)
        for group, (pattern, zero, b, _) in GROUPS.items():
            if re.fullmatch(pattern, name):
                m = rest & (mid[:, 0] > b[0]) & (mid[:, 0] < b[1]) & (mid[:, 1] > b[2]) & (mid[:, 1] < b[3]) & (mid[:, 2] > b[4]) & (mid[:, 2] < b[5])
                rest &= ~m
                if m.any():
                    jobs += [dict(lib=lib, group=group, name=name, tri=q, colour=c, shine=s, tol=tol) for q, c, s in halves(name, t[m])]
        if rest.any():
            jobs.append(dict(lib=lib, group="cabin" if inner else "body", name=name, tri=t[rest], colour=colour, shine=shine, tol=tol))
    jobs.sort(key=lambda j: -len(j["tri"]))
    with ProcessPoolExecutor(4) as pool:
        done = [r for r in pool.map(one, jobs) if r]
    palette, out, count, points = [], {}, {}, {}
    for group in ["body", "cabin", *GROUPS]:
        zero = GROUPS[group][1] if group in GROUPS else (0, 0, 0)
        pos, nor, col, index = [], [], [], []
        for g, rows, idx, shine, name in done:
            if g != group:
                continue
            index += [i + len(pos) for i in idx]
            count[name] = count.get(name, 0) + len(idx) // 3
            for r in rows:
                key = (r[6], shine)
                if key not in palette:
                    palette.append(key)
                pos.append(r[:3])
                nor.append(r[3:6])
                col.append(palette.index(key))
        assert pos, group
        points[group] = np.array(pos) - zero
        p = np.round(points[group] * 4)
        assert np.abs(p).max() < 32767, group
        pack = lambda a, t: base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
        out[group] = dict(sides=GROUPS[group][3] if group in GROUPS else 1, zero=zero, p=pack(p, "<i2"), n=pack(nor, "i1"), c=pack(col, "u1"), i=pack(index, "<u4" if len(pos) > 65535 else "<u2"), wide=len(pos) > 65535)
        print(f"{group:11s}{len(index) // 3:7d} triangles {len(pos):7d} points")
    check(points)
    target = HERE / "model.js"
    target.write_text("/* Made by make_b3.py from the detailed 3D model of B3 and B3-S. Positions in quarter millimetres. */\nwindow.X1Model = " + json.dumps(dict(palette=[[c, s] for c, s in palette], groups=out), separators=(",", ":")) + ";\n")
    print(sum(count.values()), "triangles,", target.stat().st_size // 1024, "KB")
    print(sorted(((v, k) for k, v in count.items()), reverse=True)[:14])


if __name__ == "__main__":
    main(*sys.argv[1:3])
