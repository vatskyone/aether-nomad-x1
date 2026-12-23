"""Weight count of the B3 Plus drawing: first guess, drawn shape, and after the lighter parts. Own estimates, nothing has been weighed.

Drawn: volume of the drawn shape x density. Steel tubes: drawn length x a wall of 0.9 mm (engine mount 1.2 mm). Panels: drawn area x 1.75 kg/m2 for foam and glass with paint.
Fabric: 0.40 kg/m2 on the wing with glue, tapes and paint. Bought parts: published weights where found.
"""
UNSEEN = 0.05          # glue, clips, sealant, brackets and wire that are not drawn, on everything but the engine and the parachute
BOUGHT = 136.0         # engine case, cylinders, crankshaft, parachute, kg
UNCHANGED = 389.6      # parts whose first guess was kept, kg
# group: first guess, drawn before, drawn now, what changed
GROUPS = [
    ("Steel cage", 42.0, 47.0, 47.0, ""), ("Engine mount", 7.0, 4.0, 4.0, ""),
    ("Body panels", 15.8, 23.7, 20.8, "rear body in fabric on wooden strips instead of panels, 2.8 m2"),
    ("Windows, windscreen and their frames", 22.6, 14.2, 14.2, ""), ("Engine cover", 9.0, 5.4, 5.4, ""), ("Floor", 9.0, 6.0, 6.0, ""), ("Parachute with straps", 34.1, 31.0, 31.0, ""),
    ("Ribs", 7.9, 12.6, 9.7, "26 of the 38 ribs in 4 mm plywood instead of 6 mm"), ("False spars", 4.4, 5.7, 4.7, "round holes between the brackets"),
    ("Wing fabric", 16.0, 10.0, 10.0, ""), ("Wing nose", 10.0, 9.5, 7.8, "2 mm plywood instead of 3 mm away from the body"),
    ("Wing tanks", 20.0, 22.6, 19.8, "1.3 mm aluminium instead of 1.5 mm"), ("Plywood over the tanks", 4.2, 4.9, 4.9, ""),
    ("Tailplane frame", 3.4, 6.4, 4.0, "thinner spars and ribs"), ("Two seats", 14.0, 14.0, 9.0, "stretched cloth on a light tube frame instead of thick foam"),
    ("Starter and alternator", 9.0, 9.0, 6.8, "light models"),
]


def study() -> dict:
    cols = [UNCHANGED + sum(g[i] for g in GROUPS) for i in (1, 2, 3)]
    return dict(groups=[dict(name=g[0], first=g[1], before=g[2], now=g[3], change=g[4]) for g in GROUPS], first=cols[0], before=cols[1], now=cols[2],
                before_all=cols[1] + UNSEEN * (cols[1] - BOUGHT), now_all=cols[2] + UNSEEN * (cols[2] - BOUGHT))
