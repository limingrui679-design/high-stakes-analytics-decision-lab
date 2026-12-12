"""Evaluate frozen ACS site choices with a separately published CDC transport measure."""

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
ROOT = PROJECT.parents[3]
sys.path.insert(0, str(PROJECT.parent / "_shared"))
from portfolio_spatial import _haversine  # noqa: E402


def compute():
    closure_file = PROJECT / "site-continuity/closures.csv"
    with closure_file.open() as f:
        plans = {
            r["plan"]: tuple(r["sites"].split("|"))
            for r in csv.DictReader(f)
            if r["radius_km"] == "10"
        }
    raw = (HERE / "cdc-places.json").read_bytes()
    manifest = json.loads((HERE / "source.json").read_text())
    assert hashlib.sha256(raw).hexdigest() == manifest["sha256"]
    data = json.loads(raw)
    assert len(data) == len({r["tractfips"] for r in data}) == manifest["records"]
    points = {r["tractfips"]: tuple(r["geolocation"]["coordinates"][::-1]) for r in data}
    # Freeze facilities at the original ACS/Gazetteer design coordinates.
    from portfolio_spatial import load_spatial_tracts

    _, original = load_spatial_tracts(PROJECT)
    centers = {r["geoid"]: (r["latitude"], r["longitude"]) for r in original}
    distances = {
        s: [_haversine(centers[s], points[r["tractfips"]]) for r in data]
        for p in plans.values()
        for s in p
    }
    weight = [int(r["totalpop18plus"]) * float(r["lacktrpt_crudeprev"]) / 100 for r in data]
    counties = sorted({r["countyfips"] for r in data})
    slices = {"Massachusetts": list(range(len(data)))}
    slices.update({c: [i for i, r in enumerate(data) if r["countyfips"] == c] for c in counties})
    records = []
    for name, sites in sorted(plans.items()):
        for radius in (5, 10, 15):
            for area, indices in slices.items():
                total = sum(weight[i] for i in indices)
                per_site = {s: {i for i in indices if distances[s][i] <= radius} for s in sites}

                def evaluate(subset, per_site=per_site, total=total):
                    reached = set.union(*(per_site[s] for s in subset))
                    return sum(weight[i] for i in sorted(reached)) / total

                intact = evaluate(sites)
                scores = {s: evaluate([j for j in sites if j != s]) for s in sites}
                lost = min(sites, key=lambda s: (scores[s], s))
                assert 0 <= scores[lost] <= intact + 1e-12 <= 1 + 1e-12
                records.append(
                    dict(
                        plan=name,
                        radius=radius,
                        area=area,
                        tracts=len(indices),
                        intact=round(100 * intact, 4),
                        worst=round(100 * scores[lost], 4),
                        lost=lost,
                        sites=list(sites),
                    )
                )
    return dict(tracts=len(data), counties=len(counties), rows=records)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    check = p.parse_args().check
    text = json.dumps(compute(), indent=2, allow_nan=False) + "\n"
    dest = ROOT / "demo/transport.json"
    if check:
        if dest.read_text() != text:
            raise SystemExit("External replay changed")
    else:
        dest.write_text(text)
