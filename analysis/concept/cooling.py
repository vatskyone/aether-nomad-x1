"""Engine cooling of B3: how much air goes through the cylinders, and how hot they get.

Method: the air has to find its way from the two openings beside the spinner, through the cylinders and out under the belly.
The pressures come from NASA flight and wind-tunnel tests of the same kind of engine:
  CR-3405 (Miley and others, 1981): air flow against pressure, cylinder temperature against pressure and power, inlets, outlets.
  J. Aircraft 19-3 and 19-7 (Katz, Corsiglia, Barlow, 1982): inlet pressure in climb, with and without propeller.
SI units, temperatures in deg C. A first estimate: only pressure and temperature gauges on the real engine can confirm it.
"""
from __future__ import annotations

import math

from . import b3s, tough as t
from .core import G, RHO0, drag, isa_density, shaft_power, stall_speed, thrust

# ---- the NASA engine has six cylinders of the same bore as the four of the O-320
CYL = 4 / 6
FLOW = CYL * 1.20 / 800**0.46          # kg/s through four cylinders at sea-level density per Pa^0.46, CR-3405 figure 27
RICH, LEAN = 791.0, 861.0              # gas temperature that makes the CR-3405 formula meet the maker's chart (figure 5) at full power and in cruise
RED, LONG_LIFE, AIM = 260.0, 224.0, 246.0    # Lycoming limit 500 F; 435 F for long life; our own aim: 14 degrees below the limit
HUB = 0.42                             # part of the propeller's mean pressure rise that reaches the inlets beside the spinner: J. Aircraft 19-3, tested inlets
HUB_RANGE = (0.25, 0.55)
OIL_KW, OIL_AIM = 7.0, 107.0           # heat of the oil at full power, kW, own estimate; oil limit 118 C (245 F), aim 107 C (225 F)


def inlet(ratio: float) -> float:
    """Part of the oncoming pressure left above the cylinders. ratio = area of the stream far ahead / inlet area. Fit to both NASA test series in climb."""
    return max(0.05, 0.86 - 0.62 * ratio)


def head(dp_eff: float, kw: float, air: float, gas: float) -> float:
    """Temperature of the hottest cylinder head. dp_eff = pressure drop x density of the leaving air / sea-level density. CR-3405 equation 16."""
    x = 0.181 * (kw / CYL) ** 0.50 / max(dp_eff, 5.0) ** 0.28
    return (air + x * gas) / (1 + x)


def solve(v: float, kw: float, n_thrust: float, rho: float, air: float, a_in: float, a_out: float, suction: float, leak: float,
          cooler: float = 0.0, gas: float = RICH, hub: float = HUB, disk: float = math.pi * 2.03**2 / 4) -> dict:
    """Finds the air flow at which the pressures add up. leak and cooler: open areas beside the cylinders, m2 (0.6 of them counts)."""
    front = 0.5 * rho * v * v + hub * n_thrust / disk
    v_in = math.sqrt(2 * front / rho)
    lo, hi, rise = 0.001, 6.0, 60.0
    for i in range(160):
        if i % 40 == 0:
            lo, hi = 0.001, 6.0
        w = 0.5 * (lo + hi)
        up = front * inlet(w / rho / v_in / a_in)
        rho_out = rho * (air + 273) / (air + rise + 273)
        out = -suction * 0.5 * rho * v * v + 0.5 * rho_out * (w / rho_out / (0.85 * a_out)) ** 2
        dp = up - out
        if dp <= 0:
            hi = w
            continue
        sig = rho_out / RHO0
        cyl = FLOW * (sig * dp) ** 0.46
        side = 0.6 * (leak + cooler) * math.sqrt(2 * rho * dp)
        if cyl + side > w:
            lo = w
        else:
            hi = w
        if i % 40 == 39:             # warming of the air that passes the cylinders, CR-3405 figure 32, mixed with the air that slips past
            hot = head(sig * dp, kw, air, gas)
            rise = min(200.0, 1.43 * (sig * dp) ** -0.19 * (hot - air) * cyl / w)
    dp = max(dp, 1.0)
    v_out = w / rho_out / (0.85 * a_out)
    lost = w * v - w * v_out + suction * 0.5 * rho * v * v * a_out       # momentum the aircraft gives to the air
    return dict(dp=dp, inch=dp / 249.1, flow=w, through=cyl, upper=up, lower=out, chamber_out=v_out, rise=rise, head=head(sig * dp, kw, air, gas), sig=sig,
                area=lost / (0.5 * rho * v * v) if v > 5 else 0.0, share=cyl / w)


# ---- states of the drawing, areas in m2. a_in: opening that is free beside the gear ring of the starter. suction: pressure under the belly behind the lip,
# as part of the oncoming pressure. leak: ways past the cylinders, measured on the drawing
OLD = dict(a_in=0.0230, a_out=0.0482, suction=0.05, leak=0.150)          # walls ended 5 to 7 cm below the cover, open in the middle
SHUT = dict(a_in=0.0500, a_out=0.0482, suction=0.05, leak=0.0035)        # flap shut
OPEN = dict(a_in=0.0500, a_out=0.0850, suction=0.10, leak=0.0035)        # flap open 30 degrees
WORN = dict(OPEN, leak=0.0120)                                           # rubber seals worn or badly fitted
COOLER = 0.0080                                                          # opening through the oil cooler that counts
COUNTED = 0.042                                                          # m2 of drag at 800 kg that the performance figures already hold for cooling (sizing.py)


def climb(ac, h: float, hot: float, k: float | None = None, v: float | None = None, power: float = 1.0) -> tuple:
    """Speed, power, thrust, density, air temperature and climb rate. Without v: the speed that climbs fastest."""
    rho = isa_density(h, hot)
    kw = power * ac.engine.p_mc * ac.engine.power_factor(rho)
    vs = stall_speed(ac, ac.cl_clean, ac.mtow, rho)
    rate = lambda u: (thrust(1000 * kw, u, rho, ac.prop) - drag(ac, u, rho, ac.mtow)) * u / (ac.mtow * G)
    v = v or (k * vs if k else max((vs * (1.15 + 0.01 * i) for i in range(80)), key=rate))
    return v, kw, thrust(1000 * kw, v, rho, ac.prop), rho, 15 - 0.0065 * h + hot, rate(v)


def case(ac, h=0.0, hot=0.0, v_kt=None, k=None, power=1.0, state=None, hub=HUB, cooler=COOLER) -> dict:
    v, kw, pull, rho, air, rate = climb(ac, h, hot, k, v_kt * 0.514444 if v_kt else None, power)
    r = solve(v, kw, pull, rho, air, **(state or OPEN), cooler=0.0 if state is OLD else cooler, hub=hub)
    return r | dict(kt=v / 0.514444, kw=kw, air=air, rate=rate, oil=oil(r, kw, air, rho, cooler) if state is not OLD else None)


def oil(r: dict, kw: float, air: float, rho: float, cooler=COOLER) -> float:
    """Oil temperature in balance: the cooler takes 60 % of what it could at most."""
    flow = 0.6 * cooler * math.sqrt(2 * rho * r["dp"])
    return air + OIL_KW * kw / 119 / (0.6 * flow * 1.005)


def level(ac, h: float, hot: float, v_kt: float, state=None, m=None) -> dict:
    m = m or 0.95 * ac.mtow
    rho, v = isa_density(h, hot), v_kt * 0.514444
    kw, air = shaft_power(ac, v, h, m, hot), 15 - 0.0065 * h + hot
    r = solve(v, kw, drag(ac, v, rho, m), rho, air, **(state or SHUT), cooler=COOLER, gas=LEAN)
    return r | dict(kw=kw, air=air, oil=oil(r, kw, air, rho))


def ground(kw: float, hot: float = 0.0) -> dict:
    """Standing still, no wind: only the propeller blows."""
    ac, rho, air = t.BASE, isa_density(0, hot), 15 + hot
    r = solve(0.5, kw, thrust(1000 * kw, 0.5, rho, ac.prop), rho, air, **OPEN, cooler=COOLER)
    return r | dict(air=air, oil=oil(r, kw, air, rho))


CYL_HEAT = 10.5 * 700.0                # J/K, one cylinder with head: 10.5 kg of steel and aluminium


def minutes_until(r: dict, start: float = 200.0, limit: float = RED) -> float:
    """How long a steep climb can last before the hottest head reaches the limit, from the temperature at its start."""
    if r["head"] <= limit:
        return math.inf
    heat = r["through"] * 1005 * r["rise"] * r["flow"] / max(r["through"], 1e-6) / 4           # W per cylinder in balance
    tau = CYL_HEAT * (r["head"] - r["air"]) / heat
    return -tau * math.log((r["head"] - limit) / (r["head"] - start)) / 60


def study() -> dict:
    floats = b3s.aircraft()
    rows = {
        "best climb, standard day": case(t.BASE), "best climb, 38 C": case(t.BASE, hot=23), "climb at 80 kt, 38 C": case(t.BASE, hot=23, v_kt=80),
        "steep climb, 38 C": case(t.BASE, hot=23, k=1.2), "strip at 2,000 m, 22 C": case(t.BASE, h=2000, hot=20),
        "B3 Plus at 1,045 kg, 38 C": case(t.PLUS, hot=23), "on floats, 38 C": case(floats, hot=23), "on floats at 80 kt, 38 C": case(floats, hot=23, v_kt=80)}
    old = {"best climb, standard day": case(t.BASE, state=OLD), "best climb, 38 C": case(t.BASE, hot=23, state=OLD)}
    spread = {"propeller blows less": case(t.BASE, hot=23, v_kt=80, hub=HUB_RANGE[0]), "propeller blows more": case(t.BASE, hot=23, v_kt=80, hub=HUB_RANGE[1]),
              "worn seals": case(t.BASE, hot=23, v_kt=80, state=WORN), "flap left shut": case(t.BASE, hot=23, v_kt=80, state=SHUT), "nine tenths of the power": case(t.BASE, hot=23, v_kt=80, power=0.9)}
    level_ = {"90 kt at 2,440 m": level(t.BASE, 2440, 0, 90), "107 kt at 2,440 m": level(t.BASE, 2440, 0, 107), "107 kt at 2,440 m, 20 C warmer": level(t.BASE, 2440, 20, 107),
              "107 kt at 2,440 m, 20 C warmer, flap open": level(t.BASE, 2440, 20, 107, OPEN)}
    still = {"taxi, 12 kW, 38 C": ground(12, 23), "full power, standing, 38 C": ground(109, 23)}
    steep = rows["steep climb, 38 C"]
    return dict(rows=rows, old=old, spread=spread, level=level_, ground=still, steep_minutes=minutes_until(steep), standing_minutes=minutes_until(still["full power, standing, 38 C"], 150),
                cub=head(3.2 * 249.1 * 0.80, 119, 20, RICH), drag_shut=level_["107 kt at 2,440 m"]["area"], drag_open=level(t.BASE, 2440, 0, 107, OPEN)["area"], counted=COUNTED * (t.FULL / 800) ** (2 / 3))
