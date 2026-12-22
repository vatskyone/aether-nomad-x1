"""Propeller design and analysis by blade-element momentum theory.

design()  : blade shape with the lowest induced loss for one flight condition (Adkins & Liebeck, 1994).
analyse() : thrust and power of that blade at any speed, including standing still, with tip losses.
A constant-speed propeller turns its blades until it absorbs the power given to it; constant_speed()
does the same. Section data are generic (12 % cambered aerofoil), good enough to compare options.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

SOUND, NU = 338.0, 1.55e-5   # m/s and m2/s, average of sea level and cruise altitude
A0, ALPHA0, CL_MAX = 5.9, math.radians(-4.0), 1.35


@dataclass(frozen=True)
class Blade:
    r: np.ndarray       # m
    chord: np.ndarray   # m
    beta: np.ndarray    # rad
    blades: int
    diameter: float

    @property
    def activity(self) -> float:
        """Total blade area as a share of the disk (solidity)."""
        return self.blades * np.trapezoid(self.chord, self.r) / (math.pi * self.diameter**2 / 4)


def _thickness(x):
    return np.interp(x, [0.15, 0.3, 0.6, 1.0], [0.35, 0.20, 0.12, 0.09])


def section(alpha, w, chord, x):
    """Lift and drag coefficient, with Reynolds, Mach, thickness and a simple stall."""
    mach = np.clip(w / SOUND, 0, 0.90)
    cl = A0 * (alpha - ALPHA0) / np.sqrt(1 - np.minimum(mach, 0.80) ** 2)
    over = np.maximum(0.0, np.abs(cl) - CL_MAX)
    cl = np.sign(cl) * (np.minimum(np.abs(cl), CL_MAX) - 0.12 * np.minimum(over, 3.0))
    t = _thickness(x)
    re = np.maximum(5e4, w * chord / NU)
    cd = 0.0072 * (1e6 / re) ** 0.2 * (1 + 2 * t + 60 * t**4) + 0.008 * (cl - 0.4) ** 2 + 0.10 * over
    return cl, cd + 20 * np.maximum(0.0, mach - 0.72) ** 4


def design(p_w, v, rho, rpm, diameter, blades, cl_design=0.5, hub=0.15, n=60) -> Blade:
    """Minimum-induced-loss blade absorbing p_w at speed v."""
    big_r, om = diameter / 2, rpm * math.pi / 30
    x = np.linspace(hub, 0.999, n)
    lam, pc = v / (om * big_r), 2 * p_w / (rho * v**3 * math.pi * big_r**2)
    zeta, eps, chord = 0.2, np.full(n, 0.02), np.full(n, 0.1)
    for _ in range(60):
        tan_tip = lam * (1 + zeta / 2)
        phi = np.arctan(tan_tip / x)
        f = blades / 2 * (1 - x) / math.sin(math.atan(tan_tip))
        big_f = 2 / math.pi * np.arccos(np.exp(-f))
        g = big_f * x / lam * np.cos(phi) * np.sin(phi)
        w = v * (1 + zeta / 2 * np.cos(phi) ** 2 * (1 - eps * np.tan(phi))) / np.sin(phi)
        chord = 4 * math.pi * lam * g * v * big_r * zeta / (cl_design * blades) / w
        alpha = cl_design * np.sqrt(1 - np.minimum(w / SOUND, 0.8) ** 2) / A0 + ALPHA0
        eps = section(alpha, w, np.maximum(chord, 0.02), x)[1] / cl_design
        j1p = 4 * x * g * (1 + eps / np.tan(phi))
        j1, j2 = np.trapezoid(j1p, x), np.trapezoid(j1p / 2 * (1 - eps * np.tan(phi)) * np.cos(phi) ** 2, x)
        new = -j1 / (2 * j2) + math.sqrt((j1 / (2 * j2)) ** 2 + pc / j2)
        if abs(new - zeta) < 1e-7:
            break
        zeta = new
    return Blade(x * big_r, np.maximum(chord, 0.02), alpha + phi, blades, diameter)


def analyse(blade: Blade, v, rho, rpm, pitch=0.0) -> tuple[float, float]:
    """(thrust N, shaft power W) with every blade turned by pitch (rad)."""
    r, big_r, om = blade.r, blade.diameter / 2, rpm * math.pi / 30
    sigma, beta, x = blade.blades * blade.chord / (2 * math.pi * r), blade.beta + pitch, r / big_r
    lo, hi = np.full(r.size, 1e-3), np.full(r.size, math.pi / 2 - 1e-3)

    def solve(phi):
        s, c = np.sin(phi), np.cos(phi)
        f = blade.blades / 2 * (big_r - r) / (r * s) + 1e-6
        k = sigma / (4 * 2 / math.pi * np.arccos(np.exp(-f)) * s)
        cl, cd = section(beta - phi, om * r, blade.chord, x)
        cy, cx = cl * c - cd * s, cl * s + cd * c
        w = om * r / np.maximum(0.05, c + k * cx)
        return w * (s - k * cy) - v, w, cy, cx

    for _ in range(50):                      # bisection on the inflow angle at every station
        mid = 0.5 * (lo + hi)
        high = solve(mid)[0] > 0
        hi, lo = np.where(high, mid, hi), np.where(high, lo, mid)
    _, w, cy, cx = solve(0.5 * (lo + hi))
    q = 0.5 * rho * w**2 * blade.blades * blade.chord
    return float(np.trapezoid(q * cy, r)), float(np.trapezoid(q * cx * r, r) * om)


def constant_speed(blade: Blade, p_w, v, rho, rpm) -> float:
    """Thrust when the hub sets the pitch that absorbs p_w at the chosen rpm."""
    lo, hi = math.radians(-25), math.radians(25)
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if analyse(blade, v, rho, rpm, mid)[1] > p_w:
            hi = mid
        else:
            lo = mid
    return analyse(blade, v, rho, rpm, lo)[0]


# X1 operating points: standing still, lift-off and economy cruise at 2440 m (8000 ft)
GEAR = 2.54
TAKEOFF = dict(p_w=117e3, rho=1.225, rpm=5800 / GEAR)
CRUISE = dict(p_w=53e3, v=90 * 0.514444, rho=0.963, rpm=4700 / GEAR)


def best_blade(diameter, blades) -> tuple[Blade, dict]:
    """Best compromise between take-off thrust and cruise efficiency for one diameter and blade count."""
    best = None
    for cl in (0.55, 0.60, 0.65, 0.70):
        b = design(CRUISE["p_w"], CRUISE["v"], CRUISE["rho"], CRUISE["rpm"], diameter, blades, float(cl))
        eta = constant_speed(b, **CRUISE) * CRUISE["v"] / CRUISE["p_w"]
        t0, t24 = (constant_speed(b, v=v, **TAKEOFF) for v in (0.0, 24.0))
        score = eta / 0.85 + 0.25 * t24 / 2850 + 0.25 * t0 / 2950
        if best is None or score > best[1]["score"]:
            best = (b, dict(diameter=diameter, blades=blades, cl_design=float(cl), eta_cruise=eta, static=t0, liftoff=t24,
                            solidity=b.activity, tip_mach=math.pi * diameter * TAKEOFF["rpm"] / 60 / 340, score=score))
    return best


def study() -> dict:
    rows_b = [best_blade(1.78, n)[1] for n in (2, 3, 4, 5, 6, 8)]
    rows_d = [best_blade(d, 3)[1] for d in (1.60, 1.70, 1.78, 1.90, 2.05, 2.20)]
    disk = lambda kw, d: kw / (math.pi * d * d / 4)
    return dict(by_blades=rows_b, by_diameter=rows_d, disk_loading_x1=disk(117, 1.78), disk_loading_a400m=disk(8200, 5.33))


if __name__ == "__main__":
    s = study()
    for key in ("by_blades", "by_diameter"):
        print(key)
        for r in s[key]:
            print("  D {diameter:.2f} m  B {blades}  cl {cl_design:.2f}  cruise eff {eta_cruise:.3f}  static {static:.0f} N  "
                  "at 24 m/s {liftoff:.0f} N  solidity {solidity:.3f}  tip Mach {tip_mach:.2f}".format(**r))
    print("power per disk area kW/m2: X1 {disk_loading_x1:.0f}, A400M {disk_loading_a400m:.0f}".format(**s))
