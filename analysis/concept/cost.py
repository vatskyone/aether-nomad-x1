"""Ownership cost. USD. Every figure is an editable assumption, listed in docs/registers/assumptions.csv."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Ownership:
    name: str
    value: float               # aircraft value, USD
    lph: float                 # fuel burn at the planned cruise, L/h
    fuel_price: float = 1.50   # USD/L, road petrol
    engine_price: float = 59500
    tbo_h: float = 2000
    storage: float = 900       # USD/year: trailer kept at home; a rented hangar is about 5400
    insurance_rate: float = 0.035  # of value per year; 0.02 seen for experienced, 0.08 for low-time pilots
    liability: float = 1500
    inspection: float = 2500   # annual inspection, owner-assisted
    airframe_h: float = 26.0   # unscheduled airframe, gear and hull care, USD/h
    prop_h: float = 3.0
    fixed_other: float = 900   # parachute repack reserve, databases, registration

    def per_hour(self, hours: float) -> dict:
        return dict(fuel=self.lph * self.fuel_price, engine_reserve=self.engine_price / self.tbo_h + self.prop_h,
                    maintenance=self.airframe_h + self.inspection / hours,
                    insurance=(self.value * self.insurance_rate + self.liability) / hours,
                    storage=(self.storage + self.fixed_other) / hours)

    def total(self, hours: float) -> float:
        return sum(self.per_hour(hours).values())


# Private builder: own labour is free, the hull is not insured in flight, only liability is.
def diy_owner(lph: float) -> Ownership:
    return Ownership("Self-built, own maintenance, liability insurance only", 0, lph, insurance_rate=0.0, liability=1800,
                     inspection=600, airframe_h=12.0)


# Cash to build one aircraft, USD: (item, low, likely, high, thrifty, how the thrifty version does it). Estimates, not quotes.
BUILD = [
    ("Engine with exhaust, cooling and wiring", 38000, 65000, 78000, 30000, "used 180 hp Lycoming with full logbooks, inspected"),
    ("Independent engineering review and load tests", 5000, 15000, 40000, 12000, "same review; you prepare the files yourself"),
    ("Hull, side floats and tail: wood, foam, glass, resin", 9000, 14000, 22000, 12000, "same method, bought in one order"),
    ("Parachute", 10000, 13000, 19000, 13000, "kept"),
    ("Propeller", 6000, 12000, 20000, 8000, "used automatic one, overhauled"),
    ("Instruments, radio, transponder, sensors", 6000, 12000, 22000, 5000, "daylight basics, partly used"),
    ("Landing gear, big tyres, brakes, retraction", 8000, 12000, 18000, 9000, "used wheels and brakes, new tyres"),
    ("Tools, jigs and test pieces", 6000, 12000, 25000, 6000, "shared or club workshop, borrowed tools"),
    ("Wings, struts, flaps and ailerons", 7000, 10000, 17000, 8500, "same method, second-hand fittings"),
    ("Controls, fuel system, hardware", 5000, 8000, 13000, 6500, "parts from a scrapped aircraft"),
    ("Inspections, registration, test-flight insurance", 3000, 6000, 12000, 5000, "association inspectors"),
    ("Windscreen, doors, seats, sleeping floor", 3000, 5000, 9000, 4000, "flat or single-curve windows"),
    ("Paint and corrosion protection", 2000, 4000, 8000, 2500, "one plain colour"),
    ("Scale models, mock-up", 1500, 3000, 6000, 2000, "second-hand radio gear")]
CONTINGENCY = 0.20


def build_cost(n: int = 20000, seed: int = 3) -> dict:
    """Sum of the items with contingency; percentiles treat the items as independent."""
    import numpy as np
    rng = np.random.default_rng(seed)
    total = (1 + CONTINGENCY) * sum(rng.triangular(lo, mid, hi, n) for _, lo, mid, hi, _, _ in BUILD)
    p10, p50, p90 = np.percentile(total, (10, 50, 90))
    add = lambda k: (1 + CONTINGENCY) * sum(i[k] for i in BUILD)
    return dict(items=[dict(item=i, low=a, likely=m, high=c, thrifty=t, how=h) for i, a, m, c, t, h in BUILD],
                likely=add(2), low=add(1), high=add(3), thrifty=add(4), p10=float(p10), p50=float(p50), p90=float(p90))
