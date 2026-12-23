"""Turns STL parts of the 3D model into model.js for the simulator: python3 make_model.py FOLDER_WITH_STL_FILES

Parts are in millimetres: x aft from the nose, y right, z up. Small details are merged so that a phone can draw them.
Only a picture of the concept. Not a drawing to build from.
"""
import base64
import json
import re
import sys
from pathlib import Path

import numpy as np

WHITE, DARK, RED, GLASS, METAL = "f1f1ec", "555b61", "c93a2e", "a9c3cf", "8d959b"
# part: colour, size of the smallest detail kept in mm, zero point (hinge) in mm, group
PARTS = {
    **{k: (WHITE, 3, None, "body") for k in ("body", "cowl", "tailplane", "fin", "door_lower_r", "door_upper_r")},
    **{k: (DARK, 6, None, "body") for k in ("body_low", "cowl_low", "cowl_top", "screen_frame", "fin_front", "door_sill_r", "strut_r", "tail_tips")},
    "tail_box": ("c9ccc8", 3, None, "body"), "body_line": (RED, 3, None, "body"), "leg_cover_r": ("aab1b6", 8, (1150, 420, 720), "arm"),
    "floor": ("c9b48c", 5, None, "inside"), "controls": (DARK, 12, None, "inside"), "seat_r": ("6d747a", 10, None, "inside"),
    "pilot": ("7f9fb6", 30, None, "people"), "passenger": ("d8a878", 30, None, "people"),
    **{k: (GLASS, 6, None, "glass") for k in ("windscreen", "side_window_r", "door_glass_up_r", "door_glass_low_r")},
    "wing_r": (WHITE, 4, (0, 0, 2170), "wing"), "wing_nose_r": (DARK, 4, (0, 0, 2170), "wing"), "wing_band_r": (RED, 4, (0, 0, 2170), "wing"), "wing_light_r": ("ffe9a8", 2, (0, 0, 2170), "wing"),
    "flap_r": (WHITE, 2, (2879.3, 0, 2145.6), "flap"), "aileron_r": (WHITE, 2, (2879.3, 0, 2145.6), "aileron"),
    "elevator_r": (WHITE, 2, (6900, 0, 1702), "elevator"), "rudder": (RED, 2, (6830, 0, 1400), "rudder"),
    "arm_r": (METAL, 8, (1150, 420, 720), "arm"), "damper_r": (RED, 6, (1450, 764, 1010), "damper"), "damper_rod_r": (METAL, 6, (1468, 764, 585), "rod"),
    "wheel_r": ("4a4f54", 13, (0, 0, 0), "wheel"), "tail_leg": (DARK, 8, (5880, 0, 1478), "tail_leg"), "tail_wheel": ("4a4f54", 9, (0, 0, 0), "tail_wheel"),
    "tail_cover_r": (DARK, 2, (6382, 60, 1311), "cover"), "propeller": ("3c4146", 11, (0, 0, 0), "propeller"), "prop_tips": (RED, 9, (0, 0, 0), "propeller"),
}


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


def main(folder):
    out, total = {}, 0
    for name, (colour, cell, zero, group) in PARTS.items():
        raw = (Path(folder) / f"{name}.stl").read_bytes()
        tri = np.frombuffer(raw[84:], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].astype(float)
        v, f = simplify(tri, cell)
        pos, nor, index = smooth(v, f)
        pos = pos - np.array(zero or (0, 0, 0))
        assert len(pos) < 65536 and np.abs(pos).max() < 8191, name
        total += len(index) // 3
        pack = lambda a, t: base64.b64encode(a.astype(t).tobytes()).decode()
        out[re.sub("_r$", "", name)] = dict(colour=colour, group=group, sides=2 if name.endswith("_r") and name != "wheel_r" else 1, zero=zero or (0, 0, 0), p=pack(np.round(pos * 4), "<i2"), n=pack(nor, "i1"), i=pack(index, "<u2"))
    target = Path(__file__).with_name("model.js")
    target.write_text("/* Made by make_model.py from the 3D model of version B3. Positions in quarter millimetres. */\nwindow.X1Model = " + json.dumps(out, separators=(",", ":")) + ";\n")
    print(total, "triangles,", target.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1])
