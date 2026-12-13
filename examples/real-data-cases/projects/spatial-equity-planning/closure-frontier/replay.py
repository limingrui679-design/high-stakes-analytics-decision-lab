"""An exact, reduced-candidate facility frontier with an external outcome replay."""

import csv
import hashlib
import json
import sys
from functools import cache
from itertools import combinations
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parent / "_shared"))
from portfolio_spatial import (  # noqa: E402
    _haversine,
    _score_composite_need,
    load_spatial_tracts,
)


def evaluator(points, weights, centers, radius):
    if min(weights) < 0 or sum(weights) <= 0 or len(points) != len(weights):
        raise ValueError("Invalid demand")
    total = sum(weights)
    masks = {
        s: frozenset(
            i
            for i, x in enumerate(points)
            if weights[i] > 0 and _haversine(centers[s], x) <= radius
        )
        for s in centers
    }

    @cache
    def share(sites):
        reached = frozenset().union(*(masks[s] for s in sites))
        return 100 * sum(weights[i] for i in sorted(reached)) / total

    def outcomes(plan):
        # Each surviving subset is evaluated exactly once, even across different plans.
        return tuple(
            min(share(sub) for sub in combinations(plan, len(plan) - k))
            for k in range(3)
        )

    return outcomes


def select(scores, floor, closures):
    feasible = [p for p, v in scores.items() if v[0] >= floor - 1e-10]
    return min(feasible, key=lambda p: (-scores[p][closures], -scores[p][0], p)), len(
        feasible
    )


def compute():
    with (PROJECT / "site-continuity/closures.csv").open() as f:
        old = {
            r["plan"]: tuple(sorted(r["sites"].split("|")))
            for r in csv.DictReader(f)
            if r["radius_km"] == "10"
        }
    _, raw = load_spatial_tracts(PROJECT)
    scored = _score_composite_need(raw, missing_fill=None)
    candidates = set().union(*old.values())
    ranking = sorted(scored, key=lambda r: (-r["composite_need"], r["geoid"]))
    candidates.update([r["geoid"] for r in ranking if r["geoid"] not in candidates][:8])
    coords = {r["geoid"]: (r["latitude"], r["longitude"]) for r in raw}
    centers = {s: coords[s] for s in sorted(candidates)}
    evaluate = evaluator(
        [coords[r["geoid"]] for r in scored],
        [r["population"] * max(0, r["composite_need"]) for r in scored],
        centers,
        10,
    )
    scores = {p: evaluate(p) for p in combinations(centers, 5)}
    assert len(scores) == comb(len(centers), 5)
    assert all(
        100 + 1e-8 >= x >= y - 1e-8 and y >= z - 1e-8 and z >= 0
        for x, y, z in scores.values()
    )
    best = max(v[0] for v in scores.values())
    frontier = []
    highest = -1
    for p in sorted(scores, key=lambda p: (-scores[p][0], -scores[p][1], p)):
        if scores[p][1] > highest + 1e-9:
            highest = scores[p][1]
            frontier.append({"sites": p, "acs": [round(x, 5) for x in scores[p]]})
    frozen = [
        ("Original", old["composite-equity"], 1),
        ("One swap", old["outage-aware-one-swap"], 1),
    ]
    for label, frac, k in [
        ("Intact", 1, 0),
        ("One at 98%", 0.98, 1),
        ("One at 95%", 0.95, 1),
        ("Two at 95%", 0.95, 2),
        ("Two at 90%", 0.90, 2),
    ]:
        plan, count = select(scores, best * frac, k)
        assert scores[plan][0] + 1e-8 >= best * frac
        frozen.append((label, plan, count))
    # No CDC weights enter the candidate list, floor or optimisation.
    folder = PROJECT / "external-transport"
    data = (folder / "cdc-places.json").read_bytes()
    spec = json.loads((folder / "source.json").read_text())
    assert hashlib.sha256(data).hexdigest() == spec["sha256"]
    test = json.loads(data)
    assert len({r["tractfips"] for r in test}) == len(test) == spec["records"]
    weights = [
        int(r["totalpop18plus"]) * float(r["lacktrpt_crudeprev"]) / 100 for r in test
    ]
    pts = [tuple(r["geolocation"]["coordinates"][::-1]) for r in test]
    tests = {str(k): evaluator(pts, weights, centers, k) for k in [5, 10, 15]}
    rows = []
    for label, p, n in frozen:
        values = {"acs": scores[p], **{k: f(p) for k, f in tests.items()}}
        rows.append(
            dict(
                plan=label,
                sites=p,
                feasible=n,
                **{k: [round(x, 5) for x in xs] for k, xs in values.items()},
            )
        )
    # Independently reproduce previously published PLACES cells.
    baseline = json.loads((PROJECT.parents[3] / "demo/transport.json").read_text())
    for r in baseline["rows"]:
        if r["area"] == "Massachusetts":
            a, b, _ = tests[str(r["radius"])](tuple(sorted(r["sites"])))
            assert abs(a - r["intact"]) < 0.00006 and abs(b - r["worst"]) < 0.00006
    return {
        "pool": sorted(candidates),
        "plans": len(scores),
        "frontier": frontier,
        "acs": len(scored),
        "places": len(test),
        "rows": rows,
    }


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Compare with the committed result"
    )
    args = parser.parse_args()
    out = HERE / "results.json"
    result = json.dumps(compute(), indent=2, allow_nan=False, sort_keys=True) + "\n"
    if args.check:
        if out.read_text() != result:
            raise SystemExit("Results differ from the committed replay")
        print("Reproduced", out.name)
    else:
        out.write_text(result)
