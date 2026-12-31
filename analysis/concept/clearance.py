"""Can the propeller touch the ground? Landings on rough ground, seen from the side: body that rises, sinks and pitches, both wheel arms, tyres, tail wheel, bumps, brakes.

Axes as in land.py: x aft, z up, level body, parked ground at the height `ground`. Own model with estimated tyre stiffness. Nothing here is tested.
"""
from __future__ import annotations

import math

import numpy as np

from . import land as b2, tough as t
from .core import G, RHO0

HINGE = (1.150, 0.720)                       # bolt of the wheel arm
TAIL = (6.447, 0.957, 25e3, 2.5e3)           # lowest point of the tail wheel hanging free (x, z), stiffness N/m, damping
CG = (2.24, 1.42)
INERTIA = 1733.0                             # kg m2 nose up and down, as in tailwheel.py
TYRE_R, TYRE_K, TYRE_C = 0.37, 150e3, 900.0  # one wheel
RIM = 0.19                                   # m the tyre can give before the rim touches
WHEEL_KG = 2 * t.UNSPRUNG
STICK = 0.5 * RHO0 * 3.4 * 0.8 * 4.3         # nose-up moment for each (m/s)^2 with the stick pulled back, from 0.3 s after the touch
TIP = (b2.PROP_X, b2.PROP_Z, b2.PROP_D / 2)  # hub and radius of the propeller


FIRST = dict(hub=t.ARM_HUB, gear=t.GEAR_FIRST)                 # wheels as drawn before: standing 8 cm lower, less travel
NOW = dict(hub=t.on_arm(t.ARM_HUB), gear=t.GEAR_NEW)


def tracks() -> list:
    """(name, height of one bump from bottom to top, distance between bumps, single?)"""
    out = [("flat", 0.0, 5.0, False)]
    out += [(f"waves of 10 cm every {w:g} m", 0.10, w, False) for w in (1.5, 2.5, 4.0, 6.0, 9.0)]
    out += [("waves of 15 cm every 4 m", 0.15, 4.0, False), ("waves of 15 cm every 7 m", 0.15, 7.0, False)]
    out += [("one ditch, 15 cm deep, 1.2 m long", -0.15, 1.2, True), ("one hump, 15 cm high, 1 m long", 0.15, 1.0, True)]
    return out


def cases(sinks=(5.5,), pitches=(-2.0, 0.0, 4.0, 11.0), brakes=(0.05, 0.30, 0.50), phases=8, speeds=(12.0, 18.0)) -> list:
    out = []
    for s in sinks:
        for p in pitches:
            for b in brakes:
                for v in speeds:
                    for k in tracks():
                        for ph in range(1 if k[1] == 0 else phases):
                            out.append(dict(sink=s, pitch=p, brake=b, speed=v, track=k, phase=ph / phases))
    return out


def run(design, todo, mass=1010.0, seconds=2.2, dt=2.5e-4) -> dict:
    """design: hub (x, z) parked with its load, ground (z of the parked ground), gear (as t.drop). Returns the smallest gap under the propeller in every case, m."""
    g, (hx, hz), a = design["gear"], design["hub"], lambda k: np.array([c[k] for c in todo], float)
    length, ang0 = math.dist(HINGE, (hx, hz)), math.atan2(HINGE[1] - hz, hx - HINGE[0])
    sink, th, brake, v = a("sink"), np.radians(a("pitch")), a("brake"), a("speed")
    height, wave, single = (np.array([c["track"][i] for c in todo], float) for i in (1, 2, 3))
    start = a("phase") * wave
    total = g["up"] + g["down"]

    def land(x):                               # height of the track; x forward from the first touch of the wheels
        q = (x + start) / wave
        return np.where(single > 0, height * np.where(abs(x + start - wave) < wave / 2, np.cos(np.pi * (x + start - wave) / wave) ** 2, 0.0), height * (0.5 - 0.5 * np.cos(2 * np.pi * q)))

    def tyre_land(x):                          # the soft tyre lies over small bumps
        return (land(x - 0.15) + land(x) + land(x + 0.15)) / 3
    phi = np.full(len(todo), math.asin((HINGE[1] - hz + g["down"]) / length))                       # arm below the horizontal, hanging
    phi0 = math.asin((HINGE[1] - hz) / length)
    w = np.zeros(len(todo)); q = np.zeros(len(todo)); vz = -sink
    c, s = np.cos(th), np.sin(th)

    def world(px, pz, z, c, s):                # forward and up from a body point; nose up lifts points in front
        fx, fz = CG[0] - px, pz - CG[1]
        return fx * c - fz * s, z + fx * s + fz * c
    bx, bz = HINGE[0] + length * np.cos(phi), HINGE[1] - length * np.sin(phi)
    x = np.zeros(len(todo)); fx, fz = world(bx, bz, 0.0, c, s); x = x - fx                           # wheels start at x = 0
    z = tyre_land(np.zeros(len(todo))) + TYRE_R - fz
    tx, tz = world(TAIL[0], TAIL[1], z, c, s); z = z + np.maximum(0.0, tyre_land(x + tx) - tz)       # or the tail wheel first
    low = np.full(len(todo), 9.0); most = np.zeros(len(todo)); stop = np.zeros(len(todo)); squash = np.zeros(len(todo)); az = np.zeros(len(todo)); at = np.zeros(len(todo))
    v0 = v.copy()
    for i in range(int(seconds / dt)):
        c, s = np.cos(th), np.sin(th)
        dx, dz = length * np.cos(phi), length * np.sin(phi)
        bx, bz = HINGE[0] + dx, HINGE[1] - dz
        fx, fz = world(bx, bz, z, c, s)
        travel = length * (math.sin(phi0) - np.sin(phi)) + g["down"]                                  # wheel travel from hanging, upwards in the body
        vs = -dx * w                                                                                  # w: arm swinging down
        gh = tyre_land(x + fx); slope = (tyre_land(x + fx + 0.02) - gh) / 0.02
        press = np.maximum(0.0, gh + TYRE_R - fz)
        vhub = vz + fx * q + vs
        n = np.where(press > 0, np.maximum(0.0, 2 * (TYRE_K * press + 1.5e6 * np.maximum(0, press - RIM) + TYRE_C * np.clip(v * slope - vhub, -3, 6))), 0.0)
        aft = n * (brake * (v > 0.5) + slope)
        f = g["preload"] + np.where(travel >= 0, g["spring"] * travel, 1e6 * travel)
        f = f + np.where(vs > 0, np.minimum(g["blow"], g["damp"] * vs), np.maximum(-0.8 * g["blow"], 1.6 * g["damp"] * vs))
        over = travel - (total - g["stop_len"]); f = f + np.where(over > 0, g["stop_k"] * over * np.where(vs > 0, 1.0, 0.4), 0.0)
        hard = np.maximum(0.0, travel - total); f = 2 * (f + 2e6 * hard)
        torque = f * dx                                                                                # damper on the arm, pushes the wheel down
        drop = fz - (gh)                                           # hub above the ground, the brake pulls at the ground
        hinge_drop = dz * c + drop
        arm_i = WHEEL_KG * length ** 2
        wdot = (torque - n * dx - aft * hinge_drop + WHEEL_KG * (G + az) * dx) / arm_i
        ahub = -dx * wdot
        up = n - WHEEL_KG * (G + az + ahub)                                                           # what the arm hands to the body
        hxw, hzw = world(HINGE[0], HINGE[1], 0.0, c, s)
        lift = 2 / 3 * mass * G * (v / v0) ** 2
        tx, tz = world(TAIL[0], TAIL[1], z, c, s)
        tp = np.maximum(0.0, tyre_land(x + tx) - tz)
        tn = np.where(tp > 0, np.maximum(0.0, TAIL[2] * tp - TAIL[3] * (vz + tx * q) + 4e5 * np.maximum(0, tp - 0.17)), 0.0)
        body = mass - WHEEL_KG
        az = (up + tn + lift) / body - G
        stick = np.clip((i * dt - 0.3) / 0.3, 0, 1) * STICK * v ** 2
        moment = stick + up * hxw + aft * hzw + torque + tn * tx - 0.5 * RHO0 * v * 3.4 * 3.8 * 4.3 ** 2 * q     # nose up is positive; the damper pushes the nose up as it pushes the arm down
        q = q + moment / INERTIA * dt
        vz = vz + az * dt; w = w + wdot * dt; w = np.clip(w, -25, 25)
        v = np.maximum(0.0, v - aft / mass * dt)
        th = th + q * dt; z = z + vz * dt; phi = np.clip(phi + w * dt, -0.6, 1.45); x = x + v * dt
        if i % 8 == 0:
            px, pz = world(TIP[0], TIP[1], z, np.cos(th), np.sin(th))
            tipx, tipz = px + TIP[2] * np.sin(th), pz - TIP[2] * np.cos(th)
            low = np.minimum(low, tipz - np.maximum(land(x + tipx), np.maximum(land(x + tipx - 0.1), land(x + tipx + 0.1))))
        most = np.maximum(most, f / (mass * G)); stop = np.maximum(stop, hard); squash = np.maximum(squash, press)
    return dict(low=low, peak=most, metal=stop, tyre=squash, pitch=np.degrees(th), left=v)


def rest(design, mass, brake=0.0) -> float:
    """Gap under the propeller when it rolls slowly with the body level: legs parked, or pressed by the brakes."""
    g, (hx, hz) = design["gear"], design["hub"]
    n = mass * G / 2
    dx, h = hx - HINGE[0], HINGE[1] - hz + TYRE_R
    f = n * (1 + brake * h / dx)
    s = (f - g["preload"]) / g["spring"] - g["down"]
    return TIP[1] - TIP[2] - (hz + s - TYRE_R + n / TYRE_K)


def table(design, sink=5.5, mass=t.FULL, speeds=(18.0,), phases=6, dt=4e-4, brakes=(0.05, 0.30, 0.50), pitches=(-2.0, 0.0, 4.0, 11.0)) -> dict:
    """Smallest gap in m for each kind of ground and each nose angle, over all brakes, speeds and places of the bumps. Also the peak load."""
    todo = cases((sink,), pitches, brakes, phases, speeds)
    r = run(design, todo, mass=mass, dt=dt)
    gap = {}
    for c, low in zip(todo, r["low"]):
        k = (c["track"][0], c["pitch"])
        gap[k] = min(gap.get(k, 9.0), float(low))
    return dict(gap=gap, peak=float(r["peak"].max()), metal=float(r["metal"].max()), level=rest(design, mass), braked=rest(design, mass, 0.5))


if __name__ == "__main__":
    for name, d in (("before", FIRST), ("now", NOW)):
        q = table(d)
        print(name, {k: round(v, 3) for k, v in q.items() if k != "gap"})
        for g in tracks():
            print("%-36s" % g[0], *("%6.0f" % (1000 * q["gap"][g[0], p]) for p in (-2.0, 0.0, 4.0, 11.0)))


