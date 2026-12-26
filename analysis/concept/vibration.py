"""Shaking from engine and propeller: how the engine moves on its rubbers, and what in the airframe hums along. A first estimate, to be measured on a real engine.

The engine is a stiff block on four rubbers (six movements). For the airframe, the beam model of the steel frame carries the engine, people, wing roots and tail as weights.
"Order" is beats per turn of the engine. This four-cylinder engine fires twice per turn (order 2). A cylinder that fires weaker than the others gives order 1/2 and 1,
and a propeller out of balance gives order 1. Two blades push air on the body with order 2.

Axes: x aft, y right, z up, metres. The block model is tested against NASA CR-3427, table 12: a Cessna 172 engine on known rubbers.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from . import b3s, fatigue as ft, frame as f
from .core import KT

IDLE, CRUISE, FULL = 700, (2200, 2500), 2700                          # turns per minute
LOSS = 0.10                                                          # share lost in the rubber, NASA CR-3427, table 2
STIFFER = 1.5                                                        # rubber is stiffer when it shakes than when it is loaded slowly. NASA CR-166021 plans with up to 2.0

# engine with everything bolted to it, from the drawn parts: kg, centre of mass, inertia about it (kg m2)
ENGINE = dict(kg=157.6, at=(0.541, 0.0, 1.271), turn=((9.70, 0.65, 0.21), (0.65, 14.54, 0.44), (0.21, 0.44, 13.62)), spin=3.118)
SHAFT = (0.085, 0.0, 1.308)                                            # propeller, middle of the hub
TORQUE = 119e3 / (FULL * math.pi / 30)                                 # N m, 160 hp at full speed
THRUST = 2700.0                                                        # N, standing still

# places of the rubbers and the way they point. kr: across, ka: along, N/m when loaded slowly
OLD = dict(at=[(0.945, y, z) for y in (0.150, -0.150) for z in (1.430, 1.230)], tilt=0.0, ka=2 * 2.4e5, kr=2 * 0.60e5)     # as first drawn: small plain rings
NEW = dict(at=[(0.945, y, z) for y in (0.1688, -0.1688) for z in (1.330 + 0.1351, 1.330 - 0.1351)], tilt=30.0, ka=1.0e6, kr=1.0e5)      # Dynafocal type 1


def lever(r) -> np.ndarray:
    """Movement of a point r away from the centre when the block moves and turns: 3 x 6."""
    return np.hstack([np.eye(3), -f.cross(np.asarray(r, float))])


def springs(m, moving=True) -> list:
    """(place, 3 x 3 stiffness) for each rubber. Tilted ones point at the line through the middle of the ring, further ahead."""
    mid = np.mean(m["at"], axis=0)
    out = []
    for p in m["at"]:
        rad = np.array([0, p[1] - mid[1], p[2] - mid[2]]); rad /= np.linalg.norm(rad)
        t = math.radians(m["tilt"])
        u = math.cos(t) * np.array([1.0, 0, 0]) + math.sin(t) * rad
        out.append((np.array(p, float), (m["kr"] * np.eye(3) + (m["ka"] - m["kr"]) * np.outer(u, u)) * (STIFFER if moving else 1.0)))
    return out


def block(e=ENGINE, turning=True) -> np.ndarray:
    """Weights of the block. A turning propeller does not follow when the engine rolls."""
    j = np.array(e["turn"], float)
    if turning:
        j[0, 0] -= e["spin"]
    out = np.zeros((6, 6)); out[:3, :3] = e["kg"] * np.eye(3); out[3:, 3:] = j
    return out


def hold(m, e=ENGINE, moving=True) -> np.ndarray:
    return sum(lever(p - np.array(e["at"])).T @ k @ lever(p - np.array(e["at"])) for p, k in springs(m, moving))


def hz(k, m) -> tuple:
    low = np.linalg.inv(np.linalg.cholesky(m))
    w, v = np.linalg.eigh(low @ k @ low.T)
    return np.sqrt(np.maximum(w, 0)) / 2 / math.pi, low.T @ v


def modes(m, e=ENGINE) -> np.ndarray:
    return hz(hold(m, e), block(e))[0]


def sag(m, e=ENGINE, g=1.0, thrust=0.0, torque=0.0) -> dict:
    """Slow movement under load, mm at the hub and the pipe end, and degrees of roll."""
    c = np.array(e["at"])
    force = np.array([0, 0, -9.81 * g * e["kg"], 0, 0, 0.0]) + lever(np.array(SHAFT) - c).T @ np.array([-thrust, 0, 0]) + np.array([0, 0, 0, torque, 0, 0])
    q = np.linalg.solve(hold(m, e, False), force)
    at = lambda p: 1000 * lever(np.array(p) - c) @ q
    return dict(hub=float(np.linalg.norm(at(SHAFT)[1:])), down=float(-at(SHAFT)[2]), pipe=float(np.linalg.norm(at(PIPE)[1:])), roll=math.degrees(q[3]), nose=math.degrees(q[4]), rubber=max(float(np.linalg.norm(at(p))) for p, _ in springs(m)))


PIPE = (0.985, 0.150, 0.750)                                           # where the exhaust passes the belly panel
HARD = dict(NEW, ka=2e8, kr=2e8)                                       # engine bolted down without rubber, to compare
KICK = 2.5                                                             # starting and stopping: this many times the full torque, own guess
PIPE_GAP = (8.0, 17.0)                                                # mm of air around the pipe in its hole: first drawing and now


def pulses(rpm, order) -> float:
    """N m, size of the shaking torque on the engine. Order 2: share of the mean torque plus the pistons; 1/2 and 1: one cylinder 10 % weaker. Own estimates, textbook size."""
    mean = TORQUE * (0.15 if rpm < 1000 else min(1.0, 0.35 + 0.65 * rpm / FULL))
    inertia = 4 * 1.05 * 0.0492 * 0.0492 * (rpm * math.pi / 30) ** 2 / 2                                # 1.05 kg of piston and rod end, crank arm 49.2 mm
    return {2: math.hypot(1.3 * mean, inertia), 1: 0.05 * mean, 0.5: 0.06 * mean}[order]


def passed(m, rpm, order=2, e=ENGINE) -> float:
    """Share of a shaking torque about the crankshaft that reaches the airframe. 1 is an engine bolted down hard."""
    k = hold(m, e) * (1 + 1j * LOSS)
    w = 2 * math.pi * rpm / 60 * order
    q = np.linalg.solve(k - w * w * block(e), np.array([0, 0, 0, 1.0, 0, 0]))
    return float(abs((k @ q)[3]))


def motion(m, rpm, order, e=ENGINE) -> np.ndarray:
    k = hold(m, e) * (1 + 1j * LOSS)
    w = 2 * math.pi * rpm / 60 * order
    return np.linalg.solve(k - w * w * block(e), np.array([0, 0, 0, pulses(rpm, order), 0, 0]))


# ---------------------------------------------------------------- the test: Cessna 172 engine, NASA CR-3427
def nasa() -> dict:
    """Table 1 and 12. The places of the rubbers are not printed. They follow from the first column (rubbers equally stiff all ways), and the second column is then a real test."""
    e = dict(kg=170.0, at=(0, 0, 0), turn=np.diag([1.747, 8.369, 8.837]), spin=0.0)
    printed = dict(R1=(68.49, 68.56, 102.26, 120.38, 145.56, 245.76), AA=(8.34, 8.69, 12.27, 14.76, 18.18, 27.52))
    x, y, z = 0.212, 0.163, 0.165
    at = [(sx * x, sy * y, z) for sx in (1, -1) for sy in (1, -1)]
    out = {}
    for name, (kr, ka) in dict(R1=(1.75e7, 1.75e7), AA=(2.83e5, 2.19e5)).items():
        s2 = 0.5
        k = 0
        for p in at:
            u = np.array([0, math.copysign(math.sqrt(s2), p[1]), math.sqrt(1 - s2)])
            k = k + lever(p).T @ (kr * np.eye(3) + (ka - kr) * np.outer(u, u)) @ lever(p)
        out[name] = list(zip(printed[name], hz(k, block(e, False))[0]))
    return out


# ---------------------------------------------------------------- airframe
MOUNT_TUBE = (0.75, 0.049)
FEET = [(1118, 379, 1604), (1118, 372, 830), (1118, -379, 1604), (1118, -372, 830)]


@lru_cache(None)
def airframe(crew=True, sizes=()):
    """Stiffness and weights of the steel frame with everything on it except the engine."""
    model = f.Model(f.tubes())
    use = {**f.SIZES, **dict(sizes)}
    k, _ = model.stiffness(use)
    items, own = f.weights(model, use, people=crew)
    n = 6 * model.n
    mass = np.zeros((n, n))
    for i, kg in enumerate(own):
        mass[6 * i:6 * i + 3, 6 * i:6 * i + 3] += kg * np.eye(3); mass[6 * i + 3:6 * i + 6, 6 * i + 3:6 * i + 6] += kg * 0.02**2 * np.eye(3)
    for kg, c, put in items:
        if put is None or abs(kg - 180.0) < 1e-6:
            continue
        b = np.zeros((n, 3))
        for a in range(3):
            L = f.Loads(model); put(L, np.eye(3)[a]); b[:, a] = L.f
        mass += kg * b @ b.T
    return model, k, mass


FRAME_LOSS = 0.04                                                      # share lost in each beat by a welded frame with panels, cables and fabric on it. Own estimate, tests of aircraft give 0.02 to 0.06


@lru_cache(None)
def shapes(top=450.0, sizes=()) -> tuple:
    """The ways in which the airframe alone can swing, up to a frequency: speeds squared, movement of the joints, and end forces of the tubes.
    sizes: other tubes to try, as ((group, (inch, inch)), ...)"""
    model, k, mass = airframe(sizes=sizes)
    n = len(k)
    low = np.linalg.inv(np.linalg.cholesky(mass + 1e-6 * np.eye(n)))
    w2, v = np.linalg.eigh(low @ k @ low.T)
    keep = w2 < (2 * math.pi * top) ** 2
    v = low.T @ v[:, keep]
    use = {**f.SIZES, **dict(sizes)}
    _, parts = model.stiffness(use)
    ends = np.einsum("mij,mjc->mic", parts, v[model.dofs])
    ss = [f.section(*use[g]) for g in model.groups]
    return model, np.maximum(w2[keep], 0), v, ends, np.array([q["a"] for q in ss]), np.array([q["z"] for q in ss])


def whole(m, e=ENGINE, sizes=(), loss=FRAME_LOSS):
    """Engine, its rubbers and the airframe together, in the swinging shapes of the airframe. The mount is much stiffer than the rubber, so each rubber hangs on the four corners by its balance of forces."""
    sh = shapes(sizes=sizes); model, w2, v = sh[:3]
    q = len(w2)
    big, w = np.zeros((q + 6, q + 6), complex), np.zeros((q + 6, q + 6))
    big[:q, :q] = np.diag(w2 * (1 + 1j * loss)); w[:q, :q] = np.eye(q); w[q:, q:] = block(e)
    for p, s in springs(m):
        b = np.zeros((6 * model.n, 3))
        for a in range(3):
            L = f.Loads(model); L.shared(FEET, p, np.eye(3)[a]); b[:, a] = L.f
        g = np.hstack([-b.T @ v, lever(p - np.array(e["at"]))])
        big += g.T @ (s * (1 + 1j * LOSS)) @ g
    return sh, big, w


SPOTS = dict(seat=(1992, 427, 786), dashboard=(1450, 538, 1551.7), tail=(6845.8, 0, 1702), cabin_roof=(3100, 445.2, 2076))
UNBALANCE = 0.2 * 0.0254                                                # m/s at the hub: the most that balancing with a meter accepts, 0.2 inches per second


ORDERS = (0.5, 1, 2)


def shaken(m, rpm, unbalance=UNBALANCE, setup=None) -> dict:
    """The airframe at one engine speed: movement of its joints (m, complex) and swing of stress (MPa) in each tube, for each order."""
    (model, w2, v, ends, area, z), k, w = setup or whole(m)
    q = len(w2)
    out = {}
    for order in ORDERS:
        om = 2 * math.pi * rpm / 60 * order
        force = np.zeros(q + 6, complex); force[q + 3] = pulses(rpm, order)
        if order == 1:                                                     # propeller out of balance pushes across the shaft. A free engine would shake at the hub with this speed
            force[q:] += lever(np.array(SHAFT) - np.array(ENGINE["at"])).T @ np.array([0, 1.0, 1.0j]) * hub_weight() * om * unbalance
        x = np.linalg.solve(k - om * om * w, force)[:q]
        e = ends @ x
        bend = np.maximum(np.hypot(abs(e[:, 4]), abs(e[:, 5])), np.hypot(abs(e[:, 10]), abs(e[:, 11])))
        out[order] = dict(u=v @ x, om=om, swing=2 * (abs(e[:, 6]) / area + bend / z) / 1e6)
    return out


def hub_weight() -> float:
    """Weight that a push across the shaft at the hub has to move when the engine hangs free, kg."""
    r = np.array(SHAFT) - np.array(ENGINE["at"])
    return 1 / float((lever(r) @ np.linalg.inv(block()) @ lever(r).T)[1, 1])


def rooms(m, speeds=(700, 900, 1200, 1600, 2000, 2200, 2300, 2400, 2500, 2600, 2700), unbalance=UNBALANCE) -> list:
    """Shaking in mm/s (peak, all orders together) at a few places, and the tube with the highest swing of stress."""
    setup = whole(m); model = setup[0][0]
    at = {s: model.near(p) for s, p in SPOTS.items()}
    out = []
    for rpm in speeds:
        q = shaken(m, rpm, unbalance, setup)
        feel = {s: 1000 * math.sqrt(sum((r["om"] * np.linalg.norm(np.abs(r["u"][6 * i:6 * i + 3]))) ** 2 for r in q.values())) for s, i in at.items()}
        total = sum(r["swing"] for r in q.values()); i = int(np.argmax(total))
        out.append(dict(rpm=rpm, feel=feel, swing=float(total[i]), tube=model.groups[i]))
    return out


BANDS = ((780, 860), (1000, 1150), (1300, 1750), (1800, 2000), (2050, 2150), (2200, 2700))


def hours(m, band, unbalance=UNBALANCE, step=20, sizes=(), loss=FRAME_LOSS) -> tuple:
    """Hours at a range of engine speeds until the hardest shaken seam has used its life, with the factor of 8 on top, and the tube it sits on."""
    setup = whole(m, sizes=sizes, loss=loss); model = setup[0][0]
    wall = np.array([{**f.SIZES, **dict(sizes)}[g][1] * 25.4 for g in model.groups])
    speeds = np.arange(band[0] + step / 2, band[1], step)
    used = np.zeros(len(model.groups))
    for rpm in speeds:
        for order, r in shaken(m, rpm, unbalance, setup).items():
            used += 3600 / len(speeds) * rpm / 60 * order / ft.life(r["swing"], "tube", wall)
    i = int(np.argmax(used))
    return float(1 / used[i] / ft.SAFE), model.groups[i]


# ---------------------------------------------------------------- parts that hum by themselves
def hum(length, d, wall=None, e=205e9, rho=7850.0, more=0.0, ends=1.5) -> float:
    """First frequency of a tube or rod between two ends, Hz. ends: 1.0 for hinges, 2.27 for built in, 1.5 for welded into a frame. more: weight carried along, kg/m."""
    i = math.pi / 64 * (d**4 - (d - 2 * wall) ** 4) if wall else math.pi / 64 * d**4
    a = math.pi / 4 * (d**2 - (d - 2 * wall) ** 2) if wall else math.pi / 4 * d**2
    return ends * math.pi / 2 / length**2 * math.sqrt(e * i / (rho * a + more))


def wire(length, d, pull, rho=7850.0) -> float:
    return math.sqrt(pull / (rho * math.pi / 4 * d * d)) / 2 / length


def whistle(d, kt) -> float:
    """Air leaves a round wire in swirls to the left and right, this many times a second."""
    return 0.2 * kt * KT / d


TAIL_PULL = 1400.0                                                       # N


def parts() -> list:
    """(name, Hz, the speeds of the engine at which order 1 and 2 meet it)."""
    alu = dict(e=69e9, rho=2700.0)
    rows = [("Front wing strut, whole length", hum(3.10, 0.0508, 0.00165, more=0.30, ends=1.0, **alu)),
            ("Front wing strut, each half beside the helper strut", hum(1.55, 0.0508, 0.00165, more=0.30, ends=1.25, **alu)),
            ("Rear wing strut, each half", hum(1.58, 0.0381, 0.00165, more=0.20, ends=1.25, **alu)),
            ("Helper strut", hum(0.571, 0.019, 0.00089, ends=1.0)), ("Tail strut, first drawing", hum(0.814, 0.020, 0.00089, ends=1.0)),
            ("Tail strut", hum(0.814, 0.0254, 0.00071, ends=1.0)), ("Tail wire, 4 mm, pulled with 1,400 N", wire(1.194, 0.004, TAIL_PULL)), ("Radio antenna", 0.56 / 0.476**2 * math.sqrt(193e9 * (0.007 / 4) ** 2 / 8000)),
            ("Longest tube of the frame, 1.13 m", 41 * 1.5)]
    return [(n, h, 60 * h, 30 * h) for n, h in rows]


# ---------------------------------------------------------------- propeller blade, from the drawn sections: radius, chord, thickness in mm
BLADE = ((82, 54, 50), (150, 82, 38), (260, 124, 30), (400, 176, 23), (560, 174, 18), (720, 148, 14), (860, 118, 11), (930, 98, 9), (1015, 80, 7))
BLADE_KG = 4.6
BLADE_E = (10e9, 14e9, 20e9)                                              # N/m2: wood alone, wood with a thin skin, wood with a thick skin. The maker does not print it


def blade(rpm, e=BLADE_E[1], cells=40) -> np.ndarray:
    """First three frequencies of a blade bending forward and back, Hz. The pull of the turning stiffens it."""
    q = np.array(BLADE) / 1000
    x = np.linspace(q[0, 0], q[-1, 0], cells + 1); l = x[1] - x[0]; mid = (x[1:] + x[:-1]) / 2
    c, t = np.interp(mid, q[:, 0], q[:, 1]), np.interp(mid, q[:, 0], q[:, 2])
    area, i = math.pi / 4 * c * t, math.pi / 64 * c * t**3
    line = area * BLADE_KG / (area.sum() * l)
    om = rpm * math.pi / 30
    pull = np.cumsum((line * mid * l)[::-1])[::-1] * om * om
    n = 2 * (cells + 1); k, m = np.zeros((n, n)), np.zeros((n, n))
    for a in range(cells):
        s = slice(2 * a, 2 * a + 4)
        k[s, s] += e * i[a] / l**3 * np.array([[12, 6 * l, -12, 6 * l], [6 * l, 4 * l * l, -6 * l, 2 * l * l], [-12, -6 * l, 12, -6 * l], [6 * l, 2 * l * l, -6 * l, 4 * l * l]])
        k[s, s] += pull[a] / 30 / l * np.array([[36, 3 * l, -36, 3 * l], [3 * l, 4 * l * l, -3 * l, -l * l], [-36, -3 * l, 36, -3 * l], [3 * l, -l * l, -3 * l, 4 * l * l]])
        m[s, s] += line[a] * l / 420 * np.array([[156, 22 * l, 54, -13 * l], [22 * l, 4 * l * l, 13 * l, -3 * l * l], [54, 13 * l, 156, -22 * l], [-13 * l, -3 * l * l, -22 * l, 4 * l * l]])
    return hz(k[2:, 2:], m[2:, 2:])[0][:3]


def blade_meets(order, mode=0, e=BLADE_E[1]) -> float | None:
    """Speed of the engine at which the beat of this order meets the blade, or nothing up to 3,000."""
    for rpm in range(300, 3001, 10):
        if rpm / 60 * order >= blade(rpm, e)[mode]:
            return rpm
    return None


def body_modes(top=60.0) -> list:
    """Frequencies of the airframe without the engine, Hz. The first six are the free movements."""
    return [float(math.sqrt(x) / 2 / math.pi) for x in shapes()[1] if 0.5 < math.sqrt(x) / 2 / math.pi < top]


@lru_cache(None)
def study() -> dict:
    kick = {n: float(np.linalg.norm(1000 * lever(np.array(PIPE) - np.array(ENGINE["at"])) @ np.linalg.solve(hold(m, moving=False), np.array([0, 0, 0, KICK * TORQUE, 0, 0])))) for n, m in (("old", OLD), ("new", NEW))}
    return dict(nasa=nasa(), modes={n: modes(m).tolist() for n, m in (("old", OLD), ("new", NEW))}, rest={n: sag(m) for n, m in (("old", OLD), ("new", NEW))},
                pull={n: sag(m, g=4.2) for n, m in (("old", OLD), ("new", NEW))}, power={n: sag(m, thrust=THRUST, torque=TORQUE) for n, m in (("old", OLD), ("new", NEW))}, kick=kick,
                passed={r: passed(NEW, r) for r in (700, 800, 1000, 2400)}, half={r: passed(NEW, r, 0.5) for r in (1300, 1500, 2400)}, feel={n: rooms(m) for n, m in (("old", OLD), ("new", NEW), ("hard", HARD))},
                hours={b: (hours(NEW, b), hours(HARD, b)) for b in BANDS}, parts=parts(), blade={e: [blade(r, e).tolist() for r in (0, 700, 2400, 2700)] for e in BLADE_E},
                meets={o: [[blade_meets(o, q, e) for e in BLADE_E] for q in (0, 1)] for o in (1, 2, 3, 4, 6)})


if __name__ == "__main__":
    q = study()
    for k, v in q.items():
        print(k)
        for x in (v.items() if isinstance(v, dict) else v):
            print("   ", x)
