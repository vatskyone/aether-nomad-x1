"""Atmosphere, propulsion, drag and performance. SI units unless a name says otherwise.

Concept-level methods: actuator-disk thrust with a profile-efficiency factor, parabolic
drag polar on a drag-area basis, time-stepped ground and water runs. Expect +/-10-20 %.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

G = 9.80665
RHO0 = 1.225

# Global hull constants, fitted once to the A5, SeaRey and Lake runs inside the range of published
# tank tests. They are not adjusted per aircraft.
NACA_HUMP = (0.205, 0.11)          # the same two numbers read from NACA TN 576, figure 19 (three hulls, best trim)
HUMP_BASE, HUMP_SLOPE = 0.15, 0.25  # resistance/load at load coefficient 0.35, and its slope
CL_PLANING = 1.35                   # wing lift coefficient while planing with takeoff flap
PLANING_TRIM = 6.0                  # deg
K_WETTING = 1.0                     # spray and afterbody wetting on friction
LAND_RUN_FACTOR = 1.08              # handbook land runs are on average this much longer than the ideal run
KT = 0.514444  # m/s per knot
FT = 0.3048


def isa_density(h: float, d_temp: float = 0.0) -> float:
    """ISA troposphere density at altitude h (m) with a temperature offset (K)."""
    t = 288.15 - 0.0065 * h
    p = 101325.0 * (t / 288.15) ** 5.2559
    return p / (287.053 * (t + d_temp))


@dataclass(frozen=True)
class Engine:
    name: str
    p_to: float          # kW, takeoff
    p_mc: float          # kW, maximum continuous
    bsfc: float          # kg/kWh at the best-economy point
    m_inst: float        # kg installed and wet, without propeller
    crit_alt: float = 0  # m; 0 = naturally aspirated
    fuel_density: float = 0.745  # kg/L (mogas)
    tbo_h: float = 2000
    price: float = 0     # new engine, USD

    def power_factor(self, rho: float) -> float:
        sigma = rho / RHO0
        if self.crit_alt:
            sigma_c = isa_density(self.crit_alt) / RHO0
            if sigma >= sigma_c:
                return 1.0
            sigma = sigma / sigma_c
        return max(0.0, sigma - (1 - sigma) / 7.55)  # Gagg-Ferrar

    def sfc(self, p_kw: float) -> float:
        """Specific consumption rises away from about 70 % of continuous power."""
        x = min(1.25, max(0.2, p_kw / self.p_mc))
        return self.bsfc * (1 + 1.2 * (x - 0.70) ** 2)

    def litres_per_hour(self, p_kw: float) -> float:
        return p_kw * self.sfc(p_kw) / self.fuel_density


@dataclass(frozen=True)
class Propeller:
    diameter: float
    constant_speed: bool = True
    install: float = 1.0  # wake, blockage and scrubbing factor on efficiency

    def eta_profile(self, v: float) -> float:
        x = min(1.0, v / 45.0)
        lo, hi = (0.72, 0.88) if self.constant_speed else (0.64, 0.85)
        return (lo + (hi - lo) * x) * self.install

    def power_fraction(self, v: float) -> float:
        """A fixed-pitch propeller holds the engine below rated rpm at low speed."""
        return 1.0 if self.constant_speed else 0.80 + 0.20 * min(1.0, v / 60.0)

    @property
    def area(self) -> float:
        return math.pi * self.diameter**2 / 4


def thrust(p_w: float, v: float, rho: float, prop: Propeller) -> float:
    """Actuator-disk thrust (N) for shaft power p_w (W) at airspeed v."""
    p = p_w * prop.eta_profile(v) * prop.power_fraction(v)
    if p <= 0:
        return 0.0
    k = p / (2 * rho * prop.area)  # with u = far-disk velocity: u^3 - v u^2 - k = 0
    u = max(v, k ** (1 / 3)) + 0.3 * v
    for _ in range(12):
        du = (u**3 - v * u * u - k) / (3 * u * u - 2 * v * u)
        u -= du
        if abs(du) < 1e-9:
            break
    return p / u


@dataclass(frozen=True)
class Hull:
    beam: float              # m at the step
    deadrise: float = 20.0   # deg at the step
    hump_factor: float = 1.0 # scales hump resistance (1.0 = conventional stepped hull)
    old: float = 0.0         # 0 = clean modern hull, 1 = the 1930s hulls measured in the NACA tank


@dataclass(frozen=True)
class Aircraft:
    name: str
    mtow: float           # kg
    s: float              # wing area, m2
    b: float              # span, m
    f0: float             # zero-lift drag area, cruise configuration, m2
    engine: Engine
    prop: Propeller
    cl_clean: float = 1.55
    cl_to: float = 1.95
    cl_ld: float = 2.30
    e: float = 0.80
    dcd_to: float = 0.025  # takeoff-flap drag increment, on wing area
    dcd_ld: float = 0.070
    f_gear: float = 0.0    # extra drag area with the gear down, m2
    h_thrust: float = 0.0  # thrust line above the CG, m
    l_tail: float = 4.6    # tail arm, m
    hull: Hull | None = None
    tyre: tuple = (0.50, 0.20)  # main tyre: diameter, width, m

    @property
    def ar(self) -> float:
        return self.b**2 / self.s


# ---------------------------------------------------------------- aerodynamics
def stall_speed(ac: Aircraft, cl: float, m: float | None = None, rho: float = RHO0) -> float:
    return math.sqrt(2 * (m or ac.mtow) * G / (rho * ac.s * cl))


def drag(ac: Aircraft, v: float, rho: float, m: float, f_extra: float = 0.0,
         h_wing: float | None = None) -> float:
    q = 0.5 * rho * v * v
    ge = 1.0
    if h_wing is not None:  # ground effect on induced drag
        r = (16 * h_wing / ac.b) ** 2
        ge = r / (1 + r)
    return q * (ac.f0 + f_extra) + ge * (m * G) ** 2 / (q * math.pi * ac.b**2 * ac.e)


def shaft_power(ac: Aircraft, v: float, h: float, m: float, d_temp: float = 0.0) -> float:
    """Shaft power (kW) for level flight at true airspeed v."""
    rho = isa_density(h, d_temp)
    d = drag(ac, v, rho, m)
    w = -v / 2 + math.sqrt(v * v / 4 + d / (2 * rho * ac.prop.area))
    return d * (v + w) / ac.prop.eta_profile(v) / 1000


def speed_at_power(ac: Aircraft, p_kw: float, h: float, m: float) -> float:
    lo, hi = stall_speed(ac, ac.cl_clean, m, isa_density(h)) * 1.15, 140.0
    for _ in range(50):
        v = 0.5 * (lo + hi)
        if shaft_power(ac, v, h, m) > p_kw:
            hi = v
        else:
            lo = v
    return lo


def cruise(ac: Aircraft, v: float, h: float, m: float) -> dict:
    p = shaft_power(ac, v, h, m)
    lph = ac.engine.litres_per_hour(p)
    return dict(p_kw=p, load=p / ac.engine.p_mc, lph=lph, l_100km=100 * lph / (v * 3.6))


def climb_rate(ac: Aircraft, h: float, m: float, takeoff_power: bool = False,
               d_temp: float = 0.0) -> float:
    """Best rate of climb (m/s), clean."""
    rho = isa_density(h, d_temp)
    p = (ac.engine.p_to if takeoff_power else ac.engine.p_mc) * 1000 * ac.engine.power_factor(rho)
    vs = stall_speed(ac, ac.cl_clean, m, rho)
    best = -99.0
    for k in range(24):
        v = vs * (1.15 + 0.05 * k)
        best = max(best, (thrust(p, v, rho, ac.prop) - drag(ac, v, rho, m)) * v / (m * G))
    return best


# ------------------------------------------------------------------ hydrodynamics
def planing_resistance(load: float, v: float, hull: Hull, rho_w: float = 1000.0) -> float:
    """Savitsky (1964) prismatic planing resistance (N) at fixed trim."""
    if load <= 0:
        return 0.0
    if hull.old:                          # wet rear hull and spray, which Savitsky leaves out
        return (1 - hull.old) * planing_resistance(load, v, replace(hull, old=0.0), rho_w) + hull.old * naca_planing(load, v, hull, rho_w)
    b, tau = hull.beam, PLANING_TRIM
    cv = v / math.sqrt(G * b)
    clb = load / (0.5 * rho_w * v * v * b * b)
    lo, hi = clb, clb + 0.5
    for _ in range(40):
        c0 = 0.5 * (lo + hi)
        if c0 - 0.0065 * hull.deadrise * c0**0.6 > clb:
            hi = c0
        else:
            lo = c0
    lo, hi = 0.02, 4.0
    for _ in range(40):
        lam = 0.5 * (lo + hi)
        if tau**1.1 * (0.012 * lam**0.5 + 0.0055 * lam**2.5 / cv**2) > c0:
            hi = lam
        else:
            lo = lam
    re = max(1e5, v * lam * b / 1.14e-6)
    cf = 0.075 / (math.log10(re) - 2) ** 2 + 0.0004
    friction = rho_w * v * v * lam * b * b * cf / (2 * math.cos(math.radians(hull.deadrise)))
    return load * math.tan(math.radians(tau)) + K_WETTING * friction


def naca_planing(load: float, v: float, hull: Hull, rho_w: float = 1000.0) -> float:
    """Planing resistance (N) of the PB-1, NC and S-40 hulls: straight-line fit to NACA TN 576, figures 9 and 19."""
    return 0.18 * load + 0.009 * max(0.0, v / math.sqrt(G * hull.beam) - 3.4) * rho_w * G * hull.beam**3


def hump(ac: Aircraft, m: float, rho_w: float = 1000.0) -> tuple[float, float]:
    """(hump speed m/s, resistance/load ratio). The ratio rises with beam loading.

    Trend anchored on published hull tests: load/resistance of about 6 for lightly loaded hulls
    and about 4 at a gross load coefficient of 0.75.
    """
    c_delta = m / (rho_w * ac.hull.beam**3)
    old = ac.hull.old
    ratio = (1 - old) * (HUMP_BASE + HUMP_SLOPE * (c_delta - 0.35)) + old * (NACA_HUMP[0] + NACA_HUMP[1] * (c_delta - 0.35))
    return 2.4 * math.sqrt(G * ac.hull.beam), ac.hull.hump_factor * ratio


def water_resistance(ac: Aircraft, load: float, v: float, m: float) -> float:
    vh, rh = hump(ac, m)
    if v <= vh:
        x = v / vh
        return load * rh * x * x * (3 - 2 * x)
    r_plane = planing_resistance(load, v, ac.hull)
    y = min(1.0, (v / vh - 1.0) / 0.35)
    return (1 - y) * load * rh + y * r_plane


# ------------------------------------------------------------------ field performance
MU = {"paved": 0.03, "short grass": 0.05, "long grass": 0.10, "gravel": 0.06, "rough dirt track": 0.06,
      "firm sand": 0.08, "soft wet ground": 0.18, "soft sand": 0.22, "wet snow on hull": 0.14, "dry snow on hull": 0.08}
REF_TYRE = (0.50, 0.20)  # diameter and width (m) of the common 8.00-6 tyre, to which MU applies at 920 kg
YIELDING = ("long grass", "gravel", "rough dirt track", "firm sand", "soft wet ground", "soft sand")


def rolling_friction(surface: str, tyre: tuple = REF_TYRE, m: float = 920.0) -> float:
    """Big soft tyres sink less. Wismer and Luth: pull / weight = 0.04 + 1.2 / (soil strength x width x diameter / load)."""
    if surface not in YIELDING:
        return MU[surface]
    return 0.04 + (MU[surface] - 0.04) * (m / 920.0) * REF_TYRE[0] * REF_TYRE[1] / (tyre[0] * tyre[1])


def _liftoff_speed(ac: Aircraft, m: float, rho: float, p_w: float, factor: float) -> float:
    """Lift-off speed, including the tail download that balances a high thrust line."""
    v = factor * stall_speed(ac, ac.cl_to, m, rho)
    for _ in range(4):
        download = thrust(p_w, v, rho, ac.prop) * ac.h_thrust / ac.l_tail / G
        v = factor * stall_speed(ac, ac.cl_to, m + max(0.0, download), rho)
    return v


def takeoff(ac: Aircraft, surface: str = "short grass", m: float | None = None, h: float = 0.0,
            d_temp: float = 0.0, headwind: float = 0.0, k_lof: float = 1.10, assist=None, mu_factor: float = 1.0) -> dict:
    """Run and 15 m obstacle distance. surface is a key of MU, or 'water'. Distances in m.

    assist(v, t) returns extra thrust in N at airspeed v after t seconds: jets, rockets, electric boosters.
    mu_factor makes the ground softer or rougher than the value in MU."""
    assist = assist or (lambda v, t: 0.0)
    m = m or ac.mtow
    rho = isa_density(h, d_temp)
    p = ac.engine.p_to * 1000 * ac.engine.power_factor(rho)
    v_lof = _liftoff_speed(ac, m, rho, p, k_lof)
    cl_lof = 2 * m * G / (rho * ac.s * v_lof**2)
    f_flap = ac.dcd_to * ac.s + (0.0 if surface == "water" else ac.f_gear)
    v, s, t, dt, margin = max(0.0, headwind), 0.0, 0.0, 0.05, 9.9
    while v < v_lof:
        q = 0.5 * rho * v * v
        if surface == "water":
            cl = CL_PLANING if v < 0.85 * v_lof else CL_PLANING + (cl_lof - CL_PLANING) * (v / v_lof - 0.85) / 0.15
        else:
            cl = 0.70
        lift = q * ac.s * cl
        d_air = q * (ac.f0 + f_flap) + 0.85 * q * ac.s * cl**2 / (math.pi * ac.ar * ac.e)
        load = max(0.0, m * G - lift)
        vg = v - headwind
        r = water_resistance(ac, load, vg, m) if surface == "water" else mu_factor * rolling_friction(surface, ac.tyre, m) * load
        tr = thrust(p, v, rho, ac.prop) + assist(v, t)
        margin = min(margin, tr / max(1.0, r + d_air))
        a = (tr - d_air - r) / m
        if a < 0.05:
            return dict(run=math.inf, obstacle=math.inf, v_lof=v_lof, time=math.inf, margin=margin)
        v += a * dt
        s += vg * dt
        t += dt
    s += 0.7 * (v_lof - headwind)  # rotation
    s *= 1.0 if surface == "water" else LAND_RUN_FACTOR
    v2 = v_lof * 1.10
    gamma = math.asin(min(0.5, (thrust(p, v2, rho, ac.prop) + assist(v2, t) - drag(ac, v2, rho, m, f_flap, 6.0)) / (m * G)))
    if gamma <= 0.01:
        return dict(run=s, obstacle=math.inf, v_lof=v_lof, time=t, margin=margin)
    radius = v2**2 / (0.18 * G)
    h_tr = radius * (1 - math.cos(gamma))
    if h_tr < 15.24:
        air = radius * math.sin(gamma) + (15.24 - h_tr) / math.tan(gamma)
    else:
        air = math.sqrt(radius**2 - (radius - 15.24) ** 2)
    return dict(run=s, obstacle=s + air * (1 - headwind / v2), v_lof=v_lof, time=t, margin=margin)


def landing(ac: Aircraft, surface: str = "short grass", m: float | None = None, h: float = 0.0,
            mu_brake: float | None = None, reverse_n: float = 0.0) -> dict:
    """Stopping run and distance from 15 m. Water uses hull resistance instead of brakes."""
    m = m or ac.mtow
    mu_brake = mu_brake if mu_brake is not None else 0.30 if surface == "paved" else 0.19  # grass is slippery
    rho = isa_density(h)
    v_td = 1.10 * stall_speed(ac, ac.cl_ld, m, rho)
    v_app = 1.25 * stall_speed(ac, ac.cl_ld, m, rho)
    v, s, dt = v_td, 1.6 * v_td if surface != "water" else 0.0, 0.05
    v_end = 0.5 if surface != "water" else 3.0  # displacement taxi speed on water
    while v > v_end:
        q = 0.5 * rho * v * v
        lift = q * ac.s * (0.5 if surface != "water" else 0.9)
        load = max(0.0, m * G - lift)
        r = max(0.16 * load, water_resistance(ac, load, v, m)) if surface == "water" else mu_brake * load
        a = (r + q * (ac.f0 + ac.dcd_ld * ac.s + ac.f_gear) + reverse_n) / m
        v -= a * dt
        s += v * dt
    air = 15.24 / math.tan(math.radians(4.5)) + (v_app**2 - v_td**2) / (2 * 0.12 * G)
    return dict(run=s, obstacle=s + air, v_app=v_app, v_td=v_td)
