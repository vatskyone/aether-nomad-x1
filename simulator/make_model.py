"""Turns STL parts of the 3D model into model.js for the simulator: python3 make_model.py "B3" or "B3-X" FOLDER_WITH_STL_FILES

Parts are in millimetres: x aft from the nose, y right, z up. Small details are merged so that a phone can draw them.
Only a picture of the concept. Not a drawing to build from.
"""
import base64
import json
import re
import sys
from pathlib import Path

import numpy as np

WHITE, DARK, BLACK, RED, GLASS, METAL, RUBBER = "f1f1ec", "555b61", "3c4146", "c93a2e", "a9c3cf", "9aa1a6", "4a4f54"


def group(names, colour, cell, zero=None, where="body"):
    """part name: colour, size of the smallest detail kept in mm, zero point (hinge) in mm, group"""
    return {k: (colour, cell, zero, where) for k in names.split()}


ROOT = (0, 0, 2170)
SHARED = {
    **group("body cowl tailplane fin door_lower_r door_upper_r", WHITE, 9),
    **group("body_low cowl_low cowl_top screen_frame fin_front door_sill_r strut_r tail_tips window_frame_r rear_scoop antenna", DARK, 11),
    **group("tail_box chine_panel", "c9ccc8", 5), **group("body_line", RED, 3),
    **group("floor", "c9b48c", 6, None, "inside"), **group("panel", DARK, 14, None, "inside"), **group("stick_r", DARK, 14, None, "inside"), **group("seat_r", "6d747a", 14, None, "inside"),
    **group("pilot", "7f9fb6", 34, None, "people"), **group("passenger", "d8a878", 34, None, "people"),
    **group("windscreen side_window_r door_glass_up_r door_glass_low_r", GLASS, 7, None, "glass"),
    **group("wing_top_r wing_bottom_r", WHITE, 9, ROOT, "wing"), **group("wing_nose_r wing_top_dark_r wing_bottom_dark_r tip_bow_r landing_lights_r", DARK, 6, ROOT, "wing"), **group("wing_band_r", RED, 5, ROOT, "wing"),
    **group("flap_r", WHITE, 4, (2879.3, 0, 2145.6), "flap"), **group("aileron_r", WHITE, 4, (2883, 0, 2232), "aileron"), **group("aileron_tip_r", DARK, 4, (2883, 0, 2232), "aileron"),
    **group("elevator_r", WHITE, 3, (6900, 0, 1702), "elevator"), **group("elevator_tip_r", DARK, 3, (6900, 0, 1702), "elevator"),
    **group("rudder", RED, 3, (6830, 0, 1400), "rudder"), **group("rudder_low", DARK, 3, (6830, 0, 1400), "rudder"),
    **group("tyre_r", RUBBER, 19, (0, 0, 0), "wheel"), **group("rim_r", BLACK, 11, (0, 0, 0), "wheel"), **group("tail_wheel", RUBBER, 9, (0, 0, 0), "tail_wheel"),
    **group("prop_blades[0]", BLACK, 19, (0, 0, 0), "propeller"), **group("spinner", BLACK, 17, (0, 0, 0), "propeller"),
}
B3 = SHARED | {
    **group("chine_panel_front", "c9ccc8", 5), **group("light_bar_r", "ffe9a8", 5, ROOT, "wing"), **group("leg_cover_r", "aab1b6", 9, (1150, 420, 720), "arm"), **group("arm_r", METAL, 9, (1150, 420, 720), "arm"),
    **group("damper_r", RED, 7, (1450, 764, 1010), "damper"), **group("damper_rod_r", METAL, 7, (1468, 764, 585), "rod"), **group("tail_leg", DARK, 8, (5880, 0, 1478), "tail_leg"), **group("tail_cover_r", DARK, 3, (6100, 60, 1310), "cover"),
}
B3X = SHARED | {
    **group("light_bar belly_pod tail_pod wing_covers_r side_hatch_r step_r small_antennas mark_dark_r", DARK, 5), **group("mark_r fin_red_line_r", RED, 3), **group("small_parts_r", METAL, 6), **group("door_frame_up_r door_frame_low_r", BLACK, 6),
    **group("wing_nose_light_r wing_tip_corner_r", "6b7075", 6, ROOT, "wing"), **group("lamp_glass_r", "fff3c4", 2, ROOT, "wing"), **group("rudder_cap", DARK, 3, (6830, 0, 1400), "rudder"),
    **group("arm_r", METAL, 8, (1650, 400, 735), "arm"), **group("damper_r", METAL, 7, (1680, 604, 975), "damper"), **group("damper_rod_r", METAL, 7, (1680, 836, 392), "rod"),
    **group("tail_leg tail_fork tail_axle", DARK, 7, (6450, 0, 1352), "tail_leg"), **group("tail_brace_up_r tail_brace_low_r", DARK, 7, None, "tail_brace"), **group("tail_cover_r", DARK, 3, (5850, 84, 1287), "cover"), **group("prop_tips[0]", RED, 9, (0, 0, 0), "propeller"),
}
B3PLUS = {k: B3[k] for k in ("flap_r", "aileron_r")}     # only what differs from B3; the simulator takes the rest from there
MODELS = {"B3 Plus": (B3PLUS, "model-plus.js", "X1ModelPlus"), "B3": (B3, "model.js", "X1Model"), "B3-X": (B3X, "model-x.js", "X1ModelX")}


def simplify(tri, cell):
    p = tri.reshape(-1, 3)
    _, idx, inv = np.unique(np.round(p / cell).astype(int), axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    count = np.bincount(inv)
    v = np.stack([np.bincount(inv, p[:, i]) / count for i in range(3)], 1)
    f = inv.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return v, f


def smooth(v, f, crease=38):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    size = np.linalg.norm(n, axis=1)
    keep = size > 1e-6
    f, n, size = f[keep], n[keep], size[keep]
    u = n / size[:, None]
    around = [[] for _ in v]
    for i, t in enumerate(f):
        for k in t:
            around[k].append(i)
    limit, seen, pos, nor, index = np.cos(np.radians(crease)), {}, [], [], []
    for i, t in enumerate(f):
        for k in t:
            near = np.array(around[k])
            near = near[u[near] @ u[i] > limit]
            m = n[near].sum(0)
            m = np.round(127 * m / np.linalg.norm(m)).astype(int)
            key = (k, *m)
            if key not in seen:
                seen[key] = len(pos)
                pos.append(v[k])
                nor.append(m)
            index.append(seen[key])
    return np.array(pos), np.array(nor), np.array(index)


def main(version, folder):
    parts, file, variable = MODELS[version]
    out, total = {}, 0
    for name, (colour, cell, zero, where) in parts.items():
        raw = (Path(folder) / f"{name}.stl").read_bytes()
        tri = np.frombuffer(raw[84:], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].astype(float)
        if "[0]" in name:                      # one of three propeller blades
            turn = lambda t: np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])
            tri = np.concatenate([tri.reshape(-1, 3) @ turn(k * 2 * np.pi / 3).T for k in range(3)]).reshape(-1, 9)
        v, f = simplify(tri, cell)
        pos, nor, index = smooth(v, f)
        pos = pos - np.array(zero or (0, 0, 0))
        assert len(pos) < 65536 and np.abs(pos).max() < 8191, name
        total += len(index) // 3
        pack = lambda a, t: base64.b64encode(a.astype(t).tobytes()).decode()
        out[re.sub(r"_r$|\[0\]", "", name)] = dict(colour=colour, group=where, sides=2 if name.endswith("_r") and where != "wheel" else 1, zero=zero or (0, 0, 0), p=pack(np.round(pos * 4), "<i2"), n=pack(nor, "i1"), i=pack(index, "<u2"))
    target = Path(__file__).with_name(file)
    target.write_text(f"/* Made by make_model.py from the 3D model of version {version}. Positions in quarter millimetres. */\nwindow.{variable} = " + json.dumps(out, separators=(",", ":")) + ";\n")
    print(total, "triangles,", target.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main(*sys.argv[1:3])
