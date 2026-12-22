"""Compare model predictions with published figures for real aircraft."""
from concept.benchmarks import PUBLISHED
from concept.core import climb_rate, takeoff


def rows():
    for ac, pub in PUBLISHED.items():
        land = takeoff(ac, "paved")
        water = takeoff(ac, "water") if ac.hull else None
        pred = dict(land_run=land["run"], land_obstacle=land["obstacle"],
                    climb=climb_rate(ac, 0, ac.mtow, takeoff_power=True), water_run=water and water["run"])
        for k, (lo, hi) in pub.items():
            mid = 0.5 * (lo + hi)
            yield ac.name, k, lo, hi, pred[k], pred[k] / mid - 1


if __name__ == "__main__":
    print(f"{'aircraft':22s}{'metric':15s}{'published':>15s}{'model':>8s}{'error':>8s}")
    for n, k, lo, hi, p, e in rows():
        print(f"{n:22s}{k:15s}{lo:7.1f}-{hi:7.1f}{p:8.1f}{e:+8.0%}")
