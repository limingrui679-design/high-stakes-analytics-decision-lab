"""Refit a fixed candidate rule by jurisdiction. PLACES is opened only after all decisions."""

import gc
import hashlib
import importlib.util
import json
import sys
from itertools import combinations
from pathlib import Path
from statistics import mean

from prepare import HERE, PROJECT, STATES

spec = importlib.util.spec_from_file_location("frontier", PROJECT / "closure-frontier/replay.py")
frontier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frontier)
sys.path.insert(0, str(PROJECT.parent / "_shared"))
from portfolio_spatial import _score_composite_need, _select_hubs, load_spatial_tracts  # noqa: E402

RADII = (5, 10, 15)


def fit(rows):
    design = _score_composite_need(rows, missing_fill=None)
    # Spatial spread and high-need alternatives share a fixed budget of twenty.
    pool = set(_select_hubs(design, "composite_need", hub_count=10))
    for r in sorted(design, key=lambda v: (-v["composite_need"], v["geoid"])):
        if len(pool) == 20:
            break
        pool.add(r["geoid"])
    coords = {r["geoid"]: (r["latitude"], r["longitude"]) for r in design}
    centers = {i: coords[i] for i in sorted(pool)}
    weights = [r["population"] * max(0, r["composite_need"]) for r in design]
    plans = list(combinations(centers, 5))
    assert len(plans) == 15504

    def panel(radius, domain):
        ev = frontier.evaluator(list(coords.values()), weights, centers, radius)
        return {p: ev(p) for p in domain}

    grid = panel(10, plans)
    intact, _ = frontier.select(grid, 0, 0)
    floor = 0.95 * grid[intact][0]
    pair, n = frontier.select(grid, floor, 2)
    feasible = [p for p in plans if grid[p][0] + 1e-10 >= floor]
    assert len(feasible) == n
    # Maximise the worst fraction of the attainable two-loss coverage at each scale.
    metrics = {r: grid if r == 10 else panel(r, feasible) for r in RADII}
    best = {r: max(metrics[r][p][2] for p in feasible) for r in RADII}

    def retained(p):
        return min(metrics[r][p][2] / best[r] for r in RADII if best[r] > 0)

    robust = min(feasible, key=lambda p: (-retained(p), -grid[p][2], -grid[p][0], p))
    assert retained(robust) >= retained(pair) - 1e-9
    return centers, {
        "acs": len(design),
        "pool": sorted(pool),
        "feasible": n,
        "policies": [
            {
                "sites": list(p),
                "intact_acs": round(grid[p][0], 5),
                "acs_min_ratio": round(retained(p), 6),
            }
            for p in (intact, pair, robust)
        ],
    }


def compute(args):
    paths = [HERE / "data/processed/analysis.csv", HERE / "places.json"]
    _, acs = load_spatial_tracts(HERE)
    frozen = {}
    for prefix, key in STATES.items():
        frozen[key] = fit([x for x in acs if x["geoid"].startswith(prefix)])
        gc.collect()
    inputs = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    test = json.loads(paths[1].read_text())
    rows = []
    missing = {}
    for key, (centers, result) in frozen.items():
        records = test[key]
        assert all(STATES[r[0][:2]] == key for r in records)
        valid = [r for r in records if r[-1] is not None]
        if len(valid) < len(records):
            missing[key] = len(records) - len(valid)
        if not valid:
            continue
        for radius in RADII:
            evaluate = frontier.evaluator(
                [(a, b) for _, a, b, _, _ in valid],
                [n * p / 100 for _, _, _, n, p in valid],
                centers,
                radius,
            )
            for spec in result["policies"]:
                v = evaluate(tuple(spec["sites"]))
                assert 100 + 1e-8 >= v[0] >= v[1] >= v[2] >= 0
                spec[str(radius)] = [round(m, 5) for m in v]
        rows.append({"state": key, "places": len(valid), **result})
    assert missing == {"VT": 192} and len(rows) == 8

    def summary(group):
        return {
            str(r): [round(mean(t["policies"][i][str(r)][2] for t in group), 5) for i in range(3)]
            for r in RADII
        }

    return {
        "methods": ["Intact", "Two losses", "Three radii"],
        "omitted": missing,
        "inputs": inputs,
        "rows": rows,
        "macro": summary(rows),
        "exclude": {x["state"]: summary([r for r in rows if r != x]) for x in rows},
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    value = compute(args)
    path = Path(__file__).resolve().parent / "results.json"
    body = json.dumps(value, indent=2, allow_nan=False) + "\n"
    if args.check:
        if json.loads(path.read_text()) != value:
            raise ValueError("Computed results differ from the archive")
    else:
        path.write_text(body)
    print("Verified", len(value["rows"]), "comparisons")
