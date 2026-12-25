"""Static SVG figures for the plan, in the dossier's brand colours. No plotting library needed."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from . import baseline as b
from . import land as a

PAPER, INK, MUTED, GRID = "#F7F6F1", "#191D21", "#5B6369", "#DAD8CE"
RED, BAR, SOFT, WATER = "#D83B36", "#838C93", "#C3C6C6", "#4C6A78"
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"
MONO = "'IBM Plex Mono', Menlo, Consolas, monospace"


class Svg:
    def __init__(self, w, h, title, subtitle=""):
        self.w, self.h, self.o = w, h, []
        self.rect(0, 0, w, h, PAPER)
        self.text(32, 40, title, 19, weight=600)
        if subtitle:
            self.text(32, 62, subtitle, 13, MUTED)
        self.title = title

    def rect(self, x, y, w, h, fill, rx=0, extra=""):
        self.o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" {extra}/>')

    def line(self, x1, y1, x2, y2, c=GRID, w=1.0, dash=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d}/>')

    def path(self, pts, c=INK, w=1.6, fill="none", close=False, dash="", opacity=1.0):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + (" Z" if close else "")
        s = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<path d="{d}" fill="{fill}" fill-opacity="{opacity}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"{s}/>')

    def circle(self, x, y, r, fill="none", c=INK, w=1.6, dash=""):
        s = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{c}" stroke-width="{w}"{s}/>')

    def bar(self, x, y, w, h, fill):
        """Horizontal bar: square at the baseline, rounded at the data end."""
        r = min(4, w / 2, h / 2)
        self.o.append(f'<path d="M{x:.1f} {y:.1f} H{x + w - r:.1f} Q{x + w:.1f} {y:.1f} {x + w:.1f} {y + r:.1f} V{y + h - r:.1f} '
                      f'Q{x + w:.1f} {y + h:.1f} {x + w - r:.1f} {y + h:.1f} H{x:.1f} Z" fill="{fill}"/>')

    def text(self, x, y, s, size=12.5, c=INK, anchor="start", weight=400, mono=False):
        s = str(s).replace("&", "&amp;").replace("<", "&lt;")
        self.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{MONO if mono else FONT}" font-size="{size}" '
                      f'font-weight="{weight}" fill="{c}" text-anchor="{anchor}">{s}</text>')

    def save(self, path: Path):
        path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                        f'role="img" aria-label="{self.title}">\n' + "\n".join(self.o) + "\n</svg>\n")


def candidates(res, path):
    rows = sorted(res["candidates"].items(), key=lambda kv: kv[1]["l_100km"])
    s = Svg(960, 118 + 40 * len(rows), "What each layout costs for the same mission",
            "2 people, 220 kg payload, 400 nm at 90 kt, 38 kt stall, same field limits. Sized with the same model.")
    x1, x2, w = 340, 672, 210
    s.text(x1, 90, "Fuel, litres per 100 km", 12.5, MUTED, weight=600)
    s.text(x2, 90, "Take-off mass, kg", 12.5, MUTED, weight=600)
    fm, mm = max(r["l_100km"] for _, r in rows), max(r["mtow"] for _, r in rows)
    for i, (k, r) in enumerate(rows):
        y = 104 + 40 * i
        col = RED if k == "C" else SOFT if k == "A" else BAR
        s.text(32, y + 15, f'{k}  {r["label"]}', 12.5, weight=600 if k == "C" else 400)
        if k == "A":
            s.text(32, y + 29, "    cannot use water: shown for reference only", 10.5, MUTED)
        for x, v, m, f in ((x1, r["l_100km"], fm, "{:.1f}"), (x2, r["mtow"], mm, "{:.0f}")):
            s.bar(x, y, w * v / m, 20, col)
            s.text(x + w * v / m + 8, y + 15, f.format(v), 12.5)
    s.save(path)


def wishes(res, path):
    ref = res["reference"]
    rows = sorted(((r["change"], r["mtow"] - ref["mtow"], r["l_100km"] / ref["l_100km"] - 1) for r in res["wish_price"]),
                  key=lambda t: -t[1])
    s = Svg(960, 128 + 32 * len(rows), "What each wish costs in take-off mass",
            f'Aircraft re-sized so that it still does the whole mission. Reference: {ref["mtow"]:.0f} kg, {ref["l_100km"]:.1f} L/100 km.')
    x0, w = 402, 400
    span = max(abs(r[1]) for r in rows)
    s.text(x0, 94, "Extra take-off mass, kg", 12.5, MUTED, weight=600)
    s.text(928, 94, "Fuel use", 12.5, MUTED, "end", 600)
    for i, (t, dm, df) in enumerate(rows):
        y = 106 + 32 * i
        s.text(32, y + 14, t, 12.5)
        L = w * abs(dm) / span
        if dm >= 0:
            s.bar(x0, y, L, 18, RED if dm > 95 else BAR)
            s.text(x0 + L + 8, y + 14, f"+{dm:.0f}")
        else:
            s.rect(x0 - L, y, L, 18, WATER, 3)
            s.text(x0 + 8, y + 14, f"\u2212{-dm:.0f}")
        s.text(928, y + 14, f"{100 * df:+.0f} %".replace("-", "\u2212").replace("+0 %", "0 %"), anchor="end")
    s.line(x0, 100, x0, 106 + 32 * len(rows) - 10, INK, 1.2)
    s.save(path)


def stall_sweep(res, path):
    d = [r for r in res["stall_sweep"] if r["mtow"]]
    s = Svg(960, 380, "A stall speed of about 38 knots gives the lightest aircraft",
            "Hull layout resized for each stall speed, all other requirements unchanged")
    for x0, key, name, lo, hi, step, fmt in ((78, "mtow", "Take-off mass, kg", 900, 1200, 50, "{:.0f}"),
                                             (560, "wing", "Wing area, m\u00b2", 10, 30, 5, "{:.0f}")):
        W, y0, y1 = 350, 326, 112
        X = lambda v: x0 + W * (v - 32) / 16
        Y = lambda v: y0 + (y1 - y0) * (v - lo) / (hi - lo)
        s.text(x0 - 46, 94, name, 12.5, MUTED, weight=600)
        for g in np.arange(lo, hi + 1, step):
            s.line(x0, Y(g), x0 + W, Y(g))
            s.text(x0 - 8, Y(g) + 4, fmt.format(g), 11.5, MUTED, "end")
        for v in range(32, 49, 4):
            s.text(X(v), y0 + 20, v, 11.5, MUTED, "middle")
        s.text(x0 + W / 2, y0 + 40, "Stall speed in landing configuration, knots", 11.5, MUTED, "middle")
        pts = [(X(r["vs0"]), Y(r[key])) for r in d if lo <= r[key] <= hi]
        s.path(pts, BAR, 2.2)
        p = next(r for r in d if r["vs0"] == 38)
        s.line(X(38), y0, X(38), Y(p[key]), RED, 1.2, "3 3")
        s.circle(X(38), Y(p[key]), 5.5, RED, PAPER, 2)
        s.text(X(38) + 10, Y(p[key]) + (22 if key == "mtow" else -10), f"reference {fmt.format(p[key])}", 12.5, weight=600)
    s.save(path)


def cost(res, path):
    rows = [r for r in res["cost"] if r["case"].startswith("Self-built") and (r["hours"] == 100 or r["case"] == "Self-built")] + [r for r in res["cost"] if r["case"] == "Fully insured, paid work" and r["hours"] == 100]
    parts = [("insurance", "Insurance", RED), ("maintenance", "Maintenance", BAR), ("engine_reserve", "Engine and propeller reserve", SOFT),
             ("fuel", "Fuel", WATER), ("storage", "Storage and other", "#A9A493")]
    s = Svg(960, 352, "Doing the work yourself halves the hourly cost",
            "USD per flight hour at 90 kt on road petrol, kept on a trailer. The money to build the aircraft is not included.")
    x = 32
    for _, name, c in parts:
        s.rect(x, 82, 12, 12, c, 2)
        s.text(x + 18, 93, name, 12.5)
        x += 34 + 7.1 * len(name)
    x0, W, top = 236, 620, max(r["total"] for r in rows)
    for i, r in enumerate(rows):
        y, x = 116 + 56 * i, x0
        s.text(32, y + 15, r["case"], 13, weight=600)
        s.text(32, y + 31, f'{r["hours"]} hours a year', 12, MUTED)
        for key, _, c in parts:
            w = W * r[key] / top
            s.rect(x, y, w - 2, 32, c, 2)
            if w > 30:
                s.text(x + (w - 2) / 2, y + 21, f"{r[key]:.0f}", 12.5, "#FFFFFF" if c in (RED, WATER) else INK, "middle", 600)
            x += w
        s.text(x + 8, y + 21, f'{r["total"]:.0f}', 13.5, weight=600)
    s.save(path)


def wheels(res, path):
    """Take-off run on each surface for three tyre sizes: one dot per size."""
    rows, order = res["ideas"]["wheels"], ("short grass", "rough dirt track", "gravel", "firm sand", "long grass", "soft wet ground", "soft sand")
    s = Svg(960, 470, "Big soft wheels change little on firm ground and a lot on soft ground",
            f"Take-off run at full load ({b.MTOW:.0f} kg), sea level, no wind. Same aircraft, three tyre sizes, with their pressure on the ground.")
    x0, W, top, cols = 172, 700, 500, (BAR, RED, WATER)
    X = lambda v: x0 + W * v / top
    x = x0
    for r, c in zip(rows, cols):
        s.circle(x + 5, 90, 5.5, c, PAPER, 1.5)
        label = f'{r["name"]}, {r["pressure_kpa"]} kPa'
        s.text(x + 16, 94, label, 12.5, weight=600 if r["chosen"] else 400)
        x += 34 + 6.6 * len(label)
    y0 = 128
    for g in range(0, top + 1, 100):
        s.line(X(g), y0 - 12, X(g), y0 + 40 * len(order) - 14)
        s.text(X(g), y0 + 40 * len(order) + 4, f"{g} m", 11.5, MUTED, "middle")
    for i, k in enumerate(order):
        y, v = y0 + 6 + 40 * i, [r["run"][k] for r in rows]
        s.text(32, y + 4, k[0].upper() + k[1:], 12.5)
        s.line(X(min(v)), y, X(max(v)), y, SOFT, 3)
        for q, c in list(zip(v, cols))[::-1]:
            s.circle(X(q), y, 6, c, PAPER, 1.8)
        if max(v) - min(v) > 45:
            s.text(X(v[0]) + 12, y + 4, f"{v[0]:.0f}", 12.5)
            s.text(X(v[1]), y - 11, f"{v[1]:.0f}", 12.5, anchor="middle", weight=600)
            s.text(X(v[2]) - 12, y + 4, f"{v[2]:.0f}", 12.5, anchor="end")
        else:
            s.text(X(max(v)) + 12, y + 4, f"{min(v):.0f}" if max(v) - min(v) < 4 else f"{min(v):.0f} to {max(v):.0f}", 12.5)
    s.text(32, 452, "Soft ground varies from one step to the next: treat these as comparisons, not as promises.", 12, MUTED)
    s.save(path)


def build_money(res, path):
    """What each part of the build costs: comfortable version as a bar, thrifty version as a second bar."""
    rows, c = sorted(res["build_cost"]["items"], key=lambda r: -r["likely"]), res["build_cost"]
    s = Svg(960, 152 + 34 * len(rows), "The engine costs more than all the raw materials together",
            "Cost to build one aircraft, USD, before 20 % for surprises. Own estimates, no quotes yet.")
    x0, W, top = 372, 380, max(r["likely"] for r in rows)
    for x, col, t in ((x0, BAR, "Comfortable version"), (x0 + 170, RED, "Thrifty version")):
        s.rect(x, 82, 12, 12, col, 2)
        s.text(x + 18, 93, t, 12.5)
    for i, r in enumerate(rows):
        y = 112 + 34 * i
        s.text(32, y + 14, r["item"], 12.5)
        s.bar(x0, y, W * r["likely"] / top, 9, BAR)
        s.bar(x0, y + 11, W * r["thrifty"] / top, 9, RED)
        s.text(x0 + W * r["likely"] / top + 10, y + 14, f'{r["likely"]:,.0f}  \u2192  {r["thrifty"]:,.0f}', 12.5)
    y = 112 + 34 * len(rows) + 14
    s.text(32, y, f'Total with 20 % for surprises: about {1000 * round(c["likely"] / 1000):,.0f} against {1000 * round(c["thrifty"] / 1000):,.0f}', 13, weight=600)
    s.save(path)


def snow_lean(res, path):
    """Front view on hard snow: keel alone, and with side supports level with the keel."""
    snow, q = res["ideas"]["snow"], b.SPONSON
    lean = snow["lean_deg"][snow["first_contact"]]
    s = Svg(1000, 372, "On hard snow the belly alone is not enough",
            "Front view, sliding on the keel. Without side supports the aircraft tips over until a wing touches the snow.")
    k, gz = 34.0, 268
    for cx, a, name in ((262, lean, f"Keel only: leans {lean:.0f} degrees, wing tip down"), (742, 0.0, "Supports level with the keel: stands straight")):
        t = math.radians(a)
        F = lambda y, z: (cx + k * (y * math.cos(t) + z * math.sin(t)), gz - k * (-y * math.sin(t) + z * math.cos(t)))
        s.line(cx - 226, gz, cx + 226, gz, WATER, 2)
        for g in (1, -1):
            s.path([F(0, 1.58), F(g * 6, 1.79), F(g * 6, 1.93), F(0, 1.78)], INK, 1.3, "#2B3136", True)
            s.line(*F(g * b.STRUT[0][1], b.STRUT[0][2]), *F(g * b.STRUT[1][1], b.STRUT[1][2]), INK, 2.4)
            s.path([F(g * q["y0"], q["z_in"]), F(g * q["y1"], q["z_out"]), F(g * q["y1"], q["z_top"]), F(g * q["y0"], q["z_top"])], INK, 1.2, "#E4E2D8", True)
            if not a:
                s.path([F(g * 0.80, 0.0), F(g * 1.24, 0.0), F(g * 1.24, 0.10), F(g * 0.80, 0.10)], RED, 1.2, RED, True)
                s.line(*F(g * 1.02, 0.10), *F(g * 1.02, 0.40), RED, 3)
        s.path([F(*p) for p in [(0, 0), (0.6, 0.22), (0.66, 1.0), (0.56, 1.5), (0, 1.6), (-0.56, 1.5), (-0.66, 1.0), (-0.6, 0.22)]], INK, 1.5, "#FFFFFF", True)
        s.circle(*F(0, b.PROP_Z), k * b.PROP_D / 2, "none", MUTED, 1.2, "4 4")
        s.text(cx, gz + 34, name, 13, INK, "middle", 600)
    s.text(500, 346, "Red: tyre held at keel height, or a side ski. In soft snow the hull sinks in and the side floats steady it.", 12, MUTED, "middle")
    s.save(path)


def takeoff_aids(res, path):
    rows = res["ideas"]["takeoff_aids"]
    s = Svg(1040, 128 + 34 * len(rows), "Flying lighter or into wind beats most take-off aids",
            "Model results for the baseline at full load, with the weight of each aid on board.")
    x0, w = 344, 300
    top = max(r["grass"] for r in rows)
    s.text(x0, 94, "Grass run at sea level, m", 12.5, MUTED, weight=600)
    s.text(772, 94, "Hot mountain lake, m", 12.5, MUTED, "end", 600)
    s.text(850, 94, "Added kg", 12.5, MUTED, "end", 600)
    s.text(1008, 94, "Pushes if engine stops", 12.5, MUTED, "end", 600)
    for i, r in enumerate(rows):
        y, pick = 106 + 34 * i, r["name"].startswith(("10 kt", "100 kg"))
        s.text(32, y + 14, r["name"], 12.5, weight=600 if pick else 400)
        L = w * r["grass"] / top
        s.bar(x0, y, L, 18, RED if pick else SOFT if i == 0 else BAR)
        s.text(x0 + L + 8, y + 14, f'{r["grass"]:.0f}')
        s.text(772, y + 14, f'{r["water_hot"]:.0f}', anchor="end")
        s.text(850, y + 14, f'{r["added_kg"]:+.0f}'.replace("-", "\u2212") if r["added_kg"] else "0", anchor="end")
        s.text(1008, y + 14, r["emergency"], anchor="end")
    s.save(path)


def propeller(res, path):
    st = res["ideas"]["propeller"]
    ref = next(r for r in st["by_blades"] if r["blades"] == 3)
    s = Svg(960, 392, "A bigger propeller helps, more blades hardly do",
            "Best blade found for each case at the same engine power. Change against three blades, 1.78 m diameter.")
    for x0, rows, key, name, ticks in ((78, st["by_blades"], "blades", "Number of blades, 1.78 m diameter", (2, 3, 4, 5, 6, 8)),
                                       (560, st["by_diameter"], "diameter", "Diameter in metres, three blades", (1.6, 1.7, 1.78, 1.9, 2.05, 2.2))):
        W, y0, y1 = 316, 326, 100
        lo, hi = min(ticks), max(ticks)
        X = lambda v: x0 + W * (v - lo) / (hi - lo)
        Y = lambda v: y0 + (y1 - y0) * (v + 10) / 20
        for g in range(-10, 11, 5):
            s.line(x0, Y(g), x0 + W, Y(g), INK if g == 0 else GRID)
            s.text(x0 - 8, Y(g) + 4, f"{g:+d} %".replace("-", "\u2212") if g else "0 %", 11.5, MUTED, "end")
        for v in ticks:
            s.text(X(v), y0 + 20, v, 11.5, MUTED, "middle")
        s.text(x0 + W / 2, y0 + 42, name, 12.5, MUTED, "middle", 600)
        for m, label, c, dy in (("liftoff", "take-off thrust", RED, -9), ("eta_cruise", "cruise efficiency", WATER, 17)):
            pts = [(X(r[key]), Y(100 * (r[m] / ref[m] - 1))) for r in rows]
            s.path(pts, c, 2.2)
            for q in pts:
                s.circle(*q, 4.2, c, PAPER, 1.6)
            if key == "blades":
                s.text(pts[-1][0], pts[-1][1] + (-12 if dy < 0 else 22), label, 12, INK, "end")
            else:
                s.text(pts[-1][0] + 9, pts[-1][1] + (0 if dy < 0 else 10), label.split()[0], 12, INK)
                s.text(pts[-1][0] + 9, pts[-1][1] + (14 if dy < 0 else 24), label.split()[1], 12, INK)
    s.save(path)


def sleeping(res, path):
    """Side and top view of the cabin with two people lying behind the front seats."""
    c, H, q = res["cabin"], b.HULL, b.SPONSON
    s = Svg(1000, 660, "Room for two to sleep behind the seats",
            f'Seats slid forward and folded. Floor {c["length"]:.2f} m long, {c["width_shoulders"]:.2f} m wide at the shoulders, '
            f'{c["width_feet"]:.2f} m at the feet.')
    k, ox = 150.0, 40
    hx, fx = c["head_x"], c["feet_x"]
    P = lambda x, z: (ox + k * x, 372 - k * z)
    s.path([P(r[0], r[1]) for r in H] + [P(5.95, 0.97)] + [P(*r) for r in b.ROOF[::-1]] + [P(0.6, 0.92), P(0.2, 0.82), P(0, 0.74)],
           INK, 1.8, "#FFFFFF", True)
    s.path([P(1.42, 1.06), P(2.36, 1.49), P(3.0, 1.49), P(3.0, 1.02)], INK, 1.1, "#E3E8E9", True)
    s.path([P(1.05, b.FLOOR_Z), P(4.4, b.FLOOR_Z)], INK, 1.6)
    for x in b.BULKHEADS:
        top = 0.95 if x == b.BULKHEADS[-1] else b.FLOOR_Z
        s.line(*P(x, float(np.interp(x, H[:, 0], H[:, 1]))), *P(x, top), RED, 1.8)
    s.path([P(1.42, 0.34), P(1.42, 0.50), P(2.02, 0.56), P(2.02, 0.34)], INK, 1.2, "#E4E2D8", True)          # folded seat
    z = b.FLOOR_Z + 0.05
    s.path([P(hx, z - 0.05), P(hx, z), P(fx, z), P(fx, z - 0.05)], MUTED, 1.0, "#DAD8CE", True)                    # mattress
    s.path([P(hx + 0.28, z + 0.01), P(hx + 0.34, z + 0.22), P(hx + 0.75, z + 0.22), P(hx + 1.5, z + 0.13), P(fx - 0.10, z + 0.11),
            P(fx - 0.02, z + 0.22), P(fx, z + 0.01)], INK, 1.3, "#C3C6C6", True)
    s.circle(*P(hx + 0.15, z + 0.13), k * 0.105, "#C3C6C6", INK, 1.3)
    s.line(*P(hx, 1.72), *P(fx, 1.72), MUTED, 1)
    for x in (hx, fx):
        s.line(*P(x, 1.68), *P(x, 1.76), MUTED, 1)
    s.text(P((hx + fx) / 2, 0)[0], P(0, 1.76)[1], f'{c["length"]:.2f} m', 12.5, INK, "middle", 600)
    s.text(P(hx + 0.62, 0)[0], P(0, 0.88)[1], f'{c["headroom_head"]:.2f} m headroom', 12, INK, "middle")
    s.text(P(4.45, 0)[0], P(0, 0.60)[1], "red: watertight bulkheads", 12, INK)
    s.text(P(2.87, 0)[0], P(0, 0.13)[1], "fuel tank, keel", 12, MUTED, "middle")
    # ---- top view
    T = lambda x, y: (ox + k * x, 540 - k * y)
    top = [(r[0], max(r[3], r[5])) for r in H]
    s.path([T(x, y) for x, y in top] + [T(x, -y) for x, y in reversed(top)], INK, 1.8, "#FFFFFF", True)
    s.line(*T(4.4, 0.40), *T(4.4, -0.40), RED, 1.8)
    for g in (1, -1):
        s.path([T(1.42, g * 0.04), T(1.42, g * 0.52), T(2.02, g * 0.52), T(2.02, g * 0.04)], INK, 1.2, "#E4E2D8", True)
        y = g * 0.285
        s.path([T(hx + 0.28, y - 0.12), T(hx + 0.36, y - 0.24), T(hx + 0.85, y - 0.21), T(fx - 0.05, y - 0.10 - 0.02 * g), T(fx, y - 0.04 * g),
                T(fx - 0.05, y + 0.10 - 0.02 * g), T(hx + 0.85, y + 0.21), T(hx + 0.36, y + 0.24), T(hx + 0.28, y + 0.12)], INK, 1.3, "#C3C6C6", True)
        s.circle(*T(hx + 0.15, y), k * 0.105, "#C3C6C6", INK, 1.3)
    s.text(P(4.52, 0)[0], T(0, 0)[1] + 4, "foam-filled rear hull", 12, INK)
    s.text(P(0.42, 0)[0], T(0, 0)[1] + 4, "bow", 12, MUTED)
    s.save(path)


def cabin_frames(res, path):
    """Inside outline of each mock-up frame, seen from the front."""
    rows = res["workshop"]["cabin"]
    s = Svg(1000, 664, "Six frames for the cabin mock-up",
            "Inside shape seen from the front, all at one scale. Dimensions in millimetres, heights from the floor.")
    k = 165.0
    for i, r in enumerate(rows):
        cx, y0 = 190 + 310 * (i % 3), 340 + 262 * (i // 3)
        P = lambda y, z: (cx + k * y, y0 - k * z)
        fw, dw, rw, dh, rh = (r[n] for n in ("floor_width", "width_at_side_height", "roof_width", "side_height", "roof_height"))
        s.path([P(-fw / 2, 0), P(-dw / 2, dh), P(-rw / 2, rh), P(rw / 2, rh), P(dw / 2, dh), P(fw / 2, 0)], INK, 2.0, "#FFFFFF", True)
        s.line(*P(-dw / 2, dh), *P(dw / 2, dh), GRID, 1)
        s.text(cx, P(0, rh)[1] - 8, f"roof {1000 * rw:.0f} wide, {1000 * rh:.0f} high", 11.5, INK, "middle")
        words = f"{1000 * dw:.0f} wide at {1000 * dh:.0f} high"
        for n, line in enumerate([words] if dw > 0.9 else words.split(" at ")):
            s.text(cx, P(0, dh)[1] + 15 + 15 * n, line if n == 0 else "at " + line, 11.5, INK, "middle")
        s.text(cx, y0 - 8, f"floor {1000 * fw:.0f}", 11.5, INK, "middle")
        s.text(cx, y0 + 20, f'Frame {r["frame"]}', 13, INK, "middle", 600)
        s.text(cx, y0 + 36, "front of the cabin" if i == 0 else f'{1000 * r["from_first_frame"]:.0f} mm behind frame 1', 11.5, MUTED, "middle")
    s.save(path)


def three_view(res, path):
    """Side, top and front views generated from the same numbers the analysis uses."""
    s = Svg(1200, 950, "X1 baseline B1: rugged first",
            "Layout sketch generated from the sizing model, all views at one scale. Concept only: not a drawing to build from.")
    k, H = 48.0, b.HULL
    L = b.TAIL_X + 0.55
    # ---- side view
    ox, oz = 70, 262
    P = lambda x, z: (ox + k * x, oz - k * z)
    s.line(*P(-0.4, b.GROUND_Z), *P(9.0, b.GROUND_Z), MUTED, 1)
    d, t = b.float_level(*b.centre_of_mass()[:2])
    s.path([P(x, d + (x - 3.2) * math.tan(t)) for x in (-0.5, 9.0)], WATER, 1.4, dash="7 5")
    keel = [(r[0], r[1]) for r in H]
    s.path([P(*q) for q in [*keel, (L, 1.05), (L, 1.25), *b.ROOF[::-1], (0.6, 0.92), (0.2, 0.82), (0, 0.74)]], INK, 1.8, "#FFFFFF", True)
    s.path([P(r[0], r[2]) for r in H], BAR, 1.1)
    s.path([P(*q) for q in [(1.42, 1.04), (2.36, 1.48), (2.95, 1.48), (2.95, 1.0)]], INK, 1.2, "#CBD3D6", True)
    q = b.SPONSON
    s.path([P(*p) for p in [(3.05, 1.52), (3.15, 1.62), (4.12, 1.62), (3.86, 1.24)]], INK, 1.2, "#E4E2D8", True)        # wing and engine mount
    s.path([P(*p) for p in [(q["x0"], 0.62), (2.68, q["z_out"]), (4.2, q["z_out"]), (q["x1"], 0.66), (4.25, q["z_top"]), (2.52, q["z_top"])]],
           INK, 1.5, "#E4E2D8", True)
    s.line(*P(b.STRUT[0][0], b.STRUT[0][2]), *P(b.STRUT[1][0], b.STRUT[1][2]), INK, 4)
    le, c, z = b.WING_LE, b.CHORD, b.WING_Z
    foil = [(0, 0.03), (0.02, 0.07), (0.1, 0.115), (0.3, 0.14), (0.6, 0.10), (1, 0.015), (0.6, -0.02), (0.2, -0.03), (0.03, -0.015)]
    s.path([P(3.45, 1.66), P(3.6, 2.08), P(4.3, 2.08), P(4.5, 1.98), P(4.5, 1.82), P(4.2, 1.66)], INK, 1.5, "#E4E2D8", True)
    s.path([P(le + c * u, z + c * v) for u, v in foil], INK, 1.5, "#2B3136", True)
    s.line(*P(b.PROP_X, b.PROP_Z - b.PROP_D / 2), *P(b.PROP_X, b.PROP_Z + b.PROP_D / 2), RED, 3)
    s.path([P(*p) for p in [(7.05, 1.18), (7.65, 2.62), (8.35, 2.62), (L, 1.2)]], INK, 1.6, "#FFFFFF", True)
    s.path([P(*p) for p in [(8.0, 1.22), (8.15, 2.62)]], RED, 1.4)
    ch = math.sqrt(b.S_H / 3.6)
    s.path([P(b.TAIL_X - 0.25 * ch, b.TAIL_Z), P(b.TAIL_X + 0.1, b.TAIL_Z + 0.05), P(b.TAIL_X + 0.75 * ch, b.TAIL_Z)], INK, 3.4)
    rm, rn = b.MAIN_TYRE[0] / 2, b.NOSE_TYRE[0] / 2
    s.line(*P(1.05, 0.30), *P(b.NOSE_X, b.GROUND_Z + rn), INK, 4)
    s.line(*P(*b.SHOCK[0]), *P(*b.SHOCK[1]), RED, 4)
    s.line(*P(*b.ARM_HINGE), *P(*b.WHEEL_DOWN), INK, 5)
    s.circle(*P(*b.ARM_HINGE), 4, PAPER, INK, 1.5)
    s.circle(*P(*b.WHEEL_UP), k * rm, "none", INK, 1.3, "4 3")
    for x, r in ((b.MAIN_X, rm), (b.NOSE_X, rn)):
        s.circle(*P(x, b.GROUND_Z + r), k * r, "#3A4046", INK, 1.5)
        s.circle(*P(x, b.GROUND_Z + r), k * r * 0.4, PAPER, INK, 1)
    s.text(P(4.62, 0)[0], P(0, 0.52)[1], "wheel folded", 11.5, MUTED)
    s.text(P(4.22, 0)[0], P(0, -0.14)[1], "arm (black), spring and damper (red)", 11.5, MUTED)
    x, zc = b.centre_of_mass()[1:]
    s.circle(*P(x, zc), 6, RED, PAPER, 2)
    s.text(P(x, zc)[0] + 11, P(x, zc)[1] + 5, "CG", 12, INK, weight=600)
    s.text(P(8.98, 0)[0], P(0, 0.30)[1], "waterline at rest", 11.5, WATER, "end")
    s.text(P(8.98, 0)[0], P(0, b.GROUND_Z)[1] + 16, "ground", 11.5, MUTED, "end")
    s.text(P(b.STEP_X, 0)[0] + 4, P(0, b.GROUND_Z)[1] + 16, "step", 11.5, MUTED)
    # ---- front view
    fx, fz = 865, 262
    F = lambda y, z: (fx + k * y, fz - k * z)
    s.line(*F(-6.3, b.GROUND_Z), *F(6.3, b.GROUND_Z), MUTED, 1)
    s.line(*F(-6.3, d), *F(6.3, d), WATER, 1.4, "7 5")
    s.circle(*F(0, b.PROP_Z), k * b.PROP_D / 2, "none", RED, 1.6, "5 4")
    for g in (1, -1):
        dih = 6.0 * math.tan(math.radians(2))
        s.path([F(0, z), F(g * 6, z + dih), F(g * 6, z + dih + 0.14), F(0, z + 0.2)], INK, 1.5, "#2B3136", True)
        s.line(*F(g * b.STRUT[0][1], b.STRUT[0][2]), *F(g * b.STRUT[1][1], b.STRUT[1][2]), INK, 3)
        s.path([F(g * q["y0"], q["z_in"]), F(g * q["y1"], q["z_out"]), F(g * q["y1"], q["z_top"]), F(g * q["y0"], q["z_top"])], INK, 1.4, "#E4E2D8", True)
        s.rect(F(g * b.TRACK / 2 - b.MAIN_TYRE[1] / 2, 0)[0], F(0, b.GROUND_Z + 2 * rm)[1], k * b.MAIN_TYRE[1], k * 2 * rm, "#3A4046", 4)
    s.path([F(*p) for p in [(0, 0), (0.6, 0.22), (0.66, 1.0), (0.56, 1.5), (0, 1.6), (-0.56, 1.5), (-0.66, 1.0), (-0.6, 0.22)]], INK, 1.7, "#FFFFFF", True)
    s.path([F(*p) for p in [(0.55, 1.02), (0.46, 1.44), (-0.46, 1.44), (-0.55, 1.02)]], INK, 1.2, "#CBD3D6", True)
    # ---- top view
    tx, ty = 70, 612
    T = lambda x, y: (tx + k * x, ty - k * y)
    top = [(r[0], max(r[3], r[5])) for r in H]
    out = [*top, (L, 0.09)]
    s.path([T(x, y) for x, y in out] + [T(x, -y) for x, y in reversed(out)], INK, 1.8, "#FFFFFF", True)
    span_t = 3.6 * ch
    for g in (1, -1):
        s.path([T(q["x0"], g * 0.66), T(2.9, g * q["y1"]), T(3.8, g * q["y1"]), T(q["x1"], g * 0.66)], INK, 1.4, "#E4E2D8", True)
        xw, yw = b.WHEEL_UP[0], g * b.TRACK / 2
        s.path([T(xw + sx * rm, yw + sy * b.MAIN_TYRE[1] / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], INK, 1.2, "#3A4046", True)
        s.path([T(le, 0), T(le, g * 5.8), T(le + 0.25, g * 6), T(le + c, g * 6), T(le + c, 0)], INK, 1.6, "#FFFFFF", True, opacity=0.86)
        s.path([T(le + 0.70 * c, g * 1.0), T(le + 0.70 * c, g * 5.8)], BAR, 1.1)
        s.path([T(le, g * 1.15), T(le + c, g * 1.15)], RED, 1.3, dash="5 4")
        s.path([T(b.TAIL_X - 0.25 * ch, 0), T(b.TAIL_X - 0.25 * ch, g * span_t / 2), T(b.TAIL_X + 0.75 * ch, g * span_t / 2), T(b.TAIL_X + 0.75 * ch, 0)],
               INK, 1.5, "#FFFFFF", True, opacity=0.9)
    s.line(*T(b.PROP_X, -b.PROP_D / 2), *T(b.PROP_X, b.PROP_D / 2), RED, 3)
    s.text(T(le + c, 0)[0] + 12, T(0, 5.4)[1], "flaps and drooped ailerons", 11.5, MUTED)
    s.text(T(le, 0)[0] - 8, T(0, 1.15)[1] + 4, "wing fold", 11.5, MUTED, "end")
    # ---- facts
    base = res["baseline"]
    facts = [("Span / length", f"{b.SPAN:.1f} m / {b.LENGTH:.1f} m"), ("Wing area / chord", f"{b.S:.1f} m\u00b2 / {b.CHORD:.2f} m constant"),
             ("Width without wings and tailplane", f"{2 * q['y1']:.2f} m"), ("Take-off mass", f"{b.MTOW:.0f} kg"), ("Empty mass, with 8 % margin", f"{b.EMPTY:.0f} kg"),
             ("Engine class", "117 kW take-off, 101 kW continuous"), ("Main tyres", f"{b.MAIN_TYRE[0]:.2f} x {b.MAIN_TYRE[1]:.2f} m, soft"),
             ("Wheel travel", "about 0.22 m"), ("Belly above the ground", f"{-b.GROUND_Z:.2f} m"),
             ("Propeller tip above the ground", f"{b.PROP_Z - b.PROP_D / 2 - b.GROUND_Z:.2f} m"),
             ("Stall, landing flap", f"{base['stall_kt']:.0f} kt"), ("Depth in the water at rest", f"{d:.2f} m")]
    for i, (a, v) in enumerate(facts):
        s.text(620, 420 + 30 * i, a, 13, MUTED)
        s.text(850, 420 + 30 * i, v, 13, INK, mono=True)
    s.line(620, 800, 620 + 2 * k, 800, INK, 2)
    s.text(620 + 2 * k + 10, 804, "2 m, all views", 11.5, MUTED)
    s.save(path)


def b2_view(res, path):
    """Side, top and front views of B2, from the numbers in land.py."""
    s = Svg(1200, 930, "X1 version B2: land first, propeller in front",
            "Layout sketch generated from the sizing model, all views at one scale. Concept only: not a drawing to build from.")
    k, r = 50.0, res["land"]
    c, le, tyre = a.CHORD, a.WING_LE, a.TYRE[0] / 2
    foil = [(0, 0.03), (0.02, 0.07), (0.1, 0.115), (0.3, 0.14), (0.6, 0.10), (1, 0.015), (0.6, -0.02), (0.2, -0.03), (0.03, -0.015)]
    # ---- side view, fuselage level
    P = lambda x, z: (60 + k * x, 262 - k * z)
    s.line(*P(-0.4, 0), *P(8.0, 0), MUTED, 1)
    s.path([P(*q) for q in [(0.22, 1.12), (0.35, 1.0), (1.1, 0.80), (1.3, a.FLOOR_Z), (3.6, a.FLOOR_Z), (6.9, 1.36), (6.95, 1.62), (3.9, 2.06), (3.2, a.ROOF_Z), (1.95, a.ROOF_Z), (1.42, 1.62), (0.35, 1.56), (0.22, 1.5)]], INK, 1.8, "#FFFFFF", True)
    s.line(*P(a.FIREWALL_X, 0.80), *P(a.FIREWALL_X, 1.60), BAR, 1.1)
    s.path([P(*q) for q in [(1.50, 1.62), (1.98, 2.07), (3.25, 2.07), (3.80, 1.90), (3.80, 1.50), (1.95, 1.50)]], INK, 1.2, "#CBD3D6", True)
    s.path([P(*q) for q in [(1.95, 0.82), (1.95, 1.50), (2.75, 1.50), (2.75, 0.82)]], BAR, 1.1, close=True)
    for u in (0.18, 0.66):                                                   # V strut
        s.line(*P(2.15, 0.90), *P(le + u * c, a.WING_Z), INK, 4)
    s.path([P(le + c * u, a.WING_Z - 0.03 + c * v) for u, v in foil], INK, 1.5, "#2B3136", True)
    s.line(*P(a.PROP_X, a.PROP_Z - a.PROP_D / 2), *P(a.PROP_X, a.PROP_Z + a.PROP_D / 2), RED, 3)
    s.path([P(*q) for q in [(5.75, 1.76), (6.45, 2.62), (6.80, 2.62), (6.95, 1.40)]], INK, 1.6, "#FFFFFF", True)
    s.path([P(*q) for q in [(6.75, 1.36), (6.80, 2.62), (7.15, 2.55), (7.15, 1.45)]], RED, 1.5, "#FFFFFF", True)
    ch = math.sqrt(a.S_H / 3.8)
    s.line(*P(a.TAIL_X - 0.25 * ch, a.TAIL_Z), *P(a.TAIL_X + 0.75 * ch, a.TAIL_Z), INK, 3.4)
    s.line(*P(1.15, 0.80), *P(a.MAIN_X, tyre), INK, 5)                       # leading pivot, wheel trails behind it
    s.line(*P(1.52, 0.44), *P(1.50, 0.98), RED, 4)
    s.circle(*P(1.15, 0.80), 4, PAPER, INK, 1.5)
    s.circle(*P(a.MAIN_X, tyre), k * tyre, "#3A4046", INK, 1.5)
    s.circle(*P(a.MAIN_X, tyre), k * tyre * 0.36, PAPER, INK, 1)
    dx, dz, turn = a.TAIL_DOWN[0] - a.TAIL_PIVOT[0], a.TAIL_DOWN[1] - a.TAIL_PIVOT[1], math.radians(a.TAIL_TURN)
    s.circle(*P(a.TAIL_PIVOT[0] + dx * math.cos(turn) - dz * math.sin(turn), a.TAIL_PIVOT[1] + dx * math.sin(turn) + dz * math.cos(turn)), k * a.TAIL_R, "none", INK, 1.1, "3 2")
    s.line(*P(*a.TAIL_PIVOT), *P(*a.TAIL_DOWN), INK, 4)
    s.circle(*P(*a.TAIL_DOWN), k * a.TAIL_R, "#3A4046", INK, 1.2)
    s.path([P(a.MAIN_X, 0), P(a.TAIL_WHEEL[0], a.TAIL_WHEEL[1])], MUTED, 1, dash="4 4")
    s.text(P(5.2, 0)[0], P(0, 0.30)[1], "ground when parked", 11.5, MUTED)
    x, zc = a.centre_of_mass()[1:]
    s.circle(*P(x, zc), 6, RED, PAPER, 2)
    s.text(P(x, zc)[0] + 11, P(x, zc)[1] + 5, "CG", 12, INK, weight=600)
    s.text(P(0.2, 0)[0], P(0, -0.35)[1], "swinging arm (black), damper (red). The tail wheel folds up (dashed).", 11.5, MUTED)
    # ---- front view
    F = lambda y, z: (850 + k * y, 262 - k * z)
    s.line(*F(-6, 0), *F(6, 0), MUTED, 1)
    s.circle(*F(0, a.PROP_Z), k * a.PROP_D / 2, "none", RED, 1.6, "5 4")
    half = a.SPAN / 2
    for g in (1, -1):
        dih = half * math.tan(math.radians(1.5))
        s.path([F(0, a.WING_Z - 0.05), F(g * half, a.WING_Z - 0.05 + dih), F(g * half, a.WING_Z + 0.08 + dih), F(0, a.WING_Z + 0.13)], INK, 1.5, "#2B3136", True)
        s.line(*F(g * 0.55, 0.82), *F(g * a.STRUT_Y, a.WING_Z), INK, 3)
        s.line(*F(g * 0.55, 0.85), *F(g * (a.TRACK / 2 - 0.14), tyre), INK, 4)
        s.rect(F(g * a.TRACK / 2 - a.TYRE[1] / 2, 0)[0], F(0, 2 * tyre)[1], k * a.TYRE[1], k * 2 * tyre, "#3A4046", 4)
    w = a.CABIN_W / 2
    s.path([F(*q) for q in [(-w, 0.95), (-w + 0.08, 0.78), (w - 0.08, 0.78), (w, 0.95), (w, 1.65), (w - 0.10, a.ROOF_Z), (-w + 0.10, a.ROOF_Z), (-w, 1.65)]], INK, 1.7, "#FFFFFF", True)
    s.path([F(*q) for q in [(-w + 0.05, 1.64), (-w + 0.14, 2.05), (w - 0.14, 2.05), (w - 0.05, 1.64)]], INK, 1.2, "#CBD3D6", True)
    # ---- top view
    T = lambda x, y: (60 + k * x, 625 - k * y)
    out = [(0.22, 0.20), (0.4, 0.38), (1.1, 0.52), (1.5, w), (3.0, w), (6.95, 0.06)]
    s.path([T(x, y) for x, y in out] + [T(x, -y) for x, y in reversed(out)], INK, 1.8, "#FFFFFF", True)
    span_t = 3.8 * ch
    for g in (1, -1):
        s.path([T(a.MAIN_X + sx * tyre, g * a.TRACK / 2 + sy * a.TYRE[1] / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], INK, 1.2, "#3A4046", True)
        s.path([T(le, 0), T(le, g * (half - 0.15)), T(le + 0.2, g * half), T(le + c, g * half), T(le + c, 0)], INK, 1.6, "#FFFFFF", True, opacity=0.86)
        s.path([T(le + 0.72 * c, g * w), T(le + 0.72 * c, g * (half - 0.1))], BAR, 1.1)
        s.path([T(le + 0.72 * c, g * 3.1), T(le + c, g * 3.1)], BAR, 1.1)
        s.path([T(a.TAIL_X - 0.25 * ch, 0), T(a.TAIL_X - 0.25 * ch, g * span_t / 2), T(a.TAIL_X + 0.75 * ch, g * span_t / 2), T(a.TAIL_X + 0.75 * ch, 0)], INK, 1.5, "#FFFFFF", True, opacity=0.9)
    s.line(*T(a.PROP_X, -a.PROP_D / 2), *T(a.PROP_X, a.PROP_D / 2), RED, 3)
    s.text(T(le + c, 0)[0] + 10, T(0, 2.4)[1], "slotted flap", 11.5, MUTED)
    s.text(T(le + c, 0)[0] + 10, T(0, 4.4)[1], "drooping aileron", 11.5, MUTED)
    facts = [("Span / length", f"{a.SPAN:.1f} m / {a.LENGTH:.1f} m"), ("Wing area / chord", f"{a.S:.1f} m\u00b2 / {c:.2f} m constant"), ("Full weight", f"{r['mtow']:.0f} kg"),
             ("Empty weight, with 8 % margin", f"{r['empty']:.0f} kg"), ("Engine", "used Lycoming O-320, 160 hp"), ("Propeller", f"{a.PROP_D:.2f} m, in front"), ("Main tyres", f"{a.TYRE[0]:.2f} x {a.TYRE[1]:.2f} m, soft"),
             ("Propeller tip above the ground", f"{r['balance']['prop_clearance_level']:.2f} m, tail up"), ("Cabin width inside", f"{r['cabin']['width']:.2f} m"), ("Normal cruise", f"{r['speed_75']:.0f} kt")]
    for i, (n, v) in enumerate(facts):
        s.text(600, 440 + 32 * i, n, 13, MUTED)
        s.text(845, 440 + 32 * i, v, 13, INK, mono=True)
    s.line(600, 800, 600 + 2 * k, 800, INK, 2)
    s.text(600 + 2 * k + 10, 804, "2 m, all views", 11.5, MUTED)
    s.save(path)


def fatigue_map(res, path):
    """Side view of the steel frame with the places to look at, and how they wear."""
    from . import fatigue as fat, frame as f
    q, areas = fat.answers(None), res["fatigue"]["now"]["areas"]
    model, after = q["model"], res["fatigue"]["better"]["areas"]
    s = Svg(1180, 700, "Where the first small cracks are likely", "Side view of the steel frame, nose on the left. Landings until a crack one can find: middle estimates. The first check comes at an eighth of that.")
    k, ox, oz = 0.170, -120, 560
    at = lambda x, z: (ox + k * x, oz - k * z)
    for g, a, b, _ in model.members:
        (x1, _, z1), (x2, _, z2) = 1000 * model.p[a], 1000 * model.p[b]
        s.line(*at(x1, z1), *at(x2, z2), BAR, 2.0)
    for a, b in (((1150, 720), (1680, 370)), ((1450, 1010), (1468, 585))):
        s.line(*at(*a), *at(*b), BAR, 3.0)
    s.circle(*at(1680, 370), 0.370 * 1000 * k, c=SOFT, w=2)
    s.path([at(6085, 1360), at(6340, 1240), at(6365, 1100)], BAR, 3.0)
    spot = {"wheel arms": (1560, 440), "leg of the tail wheel": (6365, 1130), "engine mount": (1030, 1330), "lugs of the wheel arms": (1150, 757), "mount of the wheel damper": (1450, 925),
            "foot of the wing struts and rear door post": (1905, 800), "front corners below the engine": (1118, 940), "windscreen posts and front wing mount": (1450, 1615), "rear wing mount and roof": (2742, 2180),
            "side of the baggage room": (3350, 1200), "tail and tail wheel mount": (6490, 1593)}
    for i, name in enumerate(areas):
        x, y = at(*spot[name])
        s.circle(x, y, 11, RED if areas[name]["landings"] < fat.GOAL else MUTED, PAPER, 2)
        s.text(x, y + 4.3, i + 1, 12, PAPER, "middle", 600)
    y0 = 500
    s.text(560, y0 - 12, "landings now", 11.5, MUTED, "end"); s.text(700, y0 - 12, "with the changes", 11.5, MUTED, "end")
    for i, (name, v) in enumerate(areas.items()):
        x, y = 260, y0 + 12 + 16.5 * i
        s.text(x - 12, y, i + 1, 12, RED if v["landings"] < fat.GOAL else MUTED, "end", 600)
        s.text(560, y, f"{round(v['landings'], -2):,.0f}", 12, INK, "end", mono=True); s.text(700, y, f"{round(after[name]['landings'], -2):,.0f}", 12, INK, "end", mono=True)
        s.text(x, y, name, 12)
    s.save(path)


def write_all(res, out: Path):
    for name, draw in {"b2-three-view": b2_view, "layout-comparison": candidates, "wish-price": wishes, "stall-speed": stall_sweep, "cost-per-hour": cost,
                       "baseline-three-view": three_view, "takeoff-aids": takeoff_aids, "propeller-choice": propeller,
                       "sleeping-space": sleeping, "cabin-frames": cabin_frames, "wheels": wheels, "build-cost": build_money,
                       "snow-support": snow_lean, "fatigue-map": fatigue_map}.items():
        draw(res, out / f"{name}.svg")
