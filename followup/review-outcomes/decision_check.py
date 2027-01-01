"""Compare a fixed ranked queue with a uniform draw, conditional on saved outcomes."""
from pathlib import Path
import csv
from fractions import Fraction as F
from math import comb

here = Path(__file__).resolve().parent
with (here / "results" / "policy.csv").open(newline="") as src:
    rows = [r for r in csv.DictReader(src) if r["arm"] == "review" and r["key"] == "archive"]


def row(model, sample, budget, policy):
    x, = (r for r in rows if (r["model"], r["sample"], int(r["budget"]), r["policy"]) ==
          (model, sample, budget, policy))
    return [int(x[k]) for k in ("n", "corrected", "introduced", "net")]


for model, sample in [("sol", "extension"), ("terra", "brackets")]:
    n, fixes, losses, net = row(model, sample, 922, "open")
    ranked = row(model, "primary", 100, "open")[3]
    reserved = row(model, "primary", 100, "reserve_all")[3]
    expected = (70, 2, 23, 18) if model == "sol" else (72, 7, 22, 17)
    if (fixes, losses, ranked, reserved) != expected:
        raise ValueError("Changed model outcomes")
    if n != 503 or fixes - losses != net or ranked - reserved != 5:
        raise ValueError("Check population or reference policies")
    # Sample 100 distinct open cases, no replacement. A correct-to-wrong
    # change contributes -1. Each neutral record contributes zero.
    counts = [0, 0]
    for x in range(fixes + 1):
        for y in range(losses + 1):
            z = 100 - x - y
            if 0 <= z <= n - fixes - losses:
                ways = comb(fixes, x) * comb(losses, y) * comb(n - fixes - losses, z)
                counts[0] += ways
                counts[1] += ways * (x - y >= reserved)
    if counts[0] != comb(n, 100):
        raise ValueError("Incomplete sample space")
    print(model, sample, "ranked, reserved, uniform mean, chance uniform reaches reservation:",
          ranked, reserved, float(F(100 * net, n)), float(F(counts[1], counts[0])))
