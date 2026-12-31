"""Two sticks and the flap handle: are they strong enough, and how hard does the pilot have to pull?

Pilot loads on the stick as in the FAA limits for small aircraft (14 CFR 23.397 of the old rule): 167 lb fore and aft, 67 lb sideways. Air load on the flap: own estimate. Nothing is tested.
"""
from __future__ import annotations

import math

from .core import KT, RHO0

PULL, SIDE = 743.0, 298.0                    # N at the grip
YIELD, BREAK = 482e6, 655e6                  # 4130 normalized, Pa
TUBE = (22.2e-3, 3.05e-3)                    # cross tube under the cover, outside and wall
STICK = (25.4e-3, 2.11e-3)                   # upper stick
GRIP, SOCKET, PIVOT = 1.380, 0.985, 0.866    # heights above the reference, m
ROD = (12.7e-3, 0.89e-3)                     # tie rod between the sticks
ROD_ARM = 0.044                              # height of the rod above the pivot
# flaps: both sides, m2 and mean chord; moment coefficient at 40 degrees, own estimate; spring on the tube
FLAP_AREA, FLAP_CHORD, FLAP_CH = 2 * 2.845 * 0.36, 0.36, 0.41
TUBE_PER_FLAP, HANDLE_PER_TUBE, HAND = 1.80, 0.79, 0.300        # at 40 degrees: how the angles follow each other, and where the hand holds
SPRING = (45.0, 25.0)                        # Nm on the flap tube with flaps up and at 40 degrees


def tube(d, w):
    i = math.pi * (d ** 4 - (d - 2 * w) ** 4) / 64
    return i, math.pi * d * w


def sticks() -> dict:
    """Stress / limit at limit load without lasting bend, and with 1.5 to spare against breaking."""
    i, _ = tube(*STICK)
    bend = PULL * (GRIP - SOCKET) * STICK[0] / 2 / i
    j, _ = tube(*TUBE)
    twist = PULL * (GRIP - PIVOT) * TUBE[0] / 2 / (2 * j)
    push = SIDE * (GRIP - PIVOT) / ROD_ARM
    ir, ar = tube(ROD[0], ROD[1])
    buckle = math.pi ** 2 * 205e9 * ir / 0.27 ** 2
    use = lambda s, k=1.0: max(s / (k * YIELD), 1.5 * s / (k * BREAK))
    return dict(stick=use(bend), cross_tube=use(twist, 0.577), rod_force=push, rod=max(1.5 * push / buckle, use(push / ar)))


def flap_pull(knots, angle=40.0) -> float:
    """Pull at the flap handle in N to bring the flaps from here to the last step."""
    q = 0.5 * RHO0 * (knots * KT) ** 2
    m = q * FLAP_AREA * FLAP_CHORD * FLAP_CH * angle / 40.0 / TUBE_PER_FLAP - (SPRING[0] + (SPRING[1] - SPRING[0]) * angle / 40.0)
    return max(0.0, m) / HANDLE_PER_TUBE / HAND


def reach() -> dict:
    """The grip against a short pilot (1.60 m) in m: from the shoulder to the grip, stick in the middle."""
    shoulder, arm = (2.4469, 1.5575), 0.226 + 0.210 + 0.07
    return dict(need=math.dist(shoulder, (2.005, 1.390)), have=arm)
