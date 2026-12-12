"""Test five-site plans under every single-site outage, using the published case inputs."""

import argparse
import csv
import io
import json
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parent / "_shared"))
from portfolio_spatial import _haversine, _score_composite_need, load_spatial_tracts  # noqa: E402


def score_plan(plan, masks, weights):
    """Return intact and individual-outage coverage on a common positive-need denominator."""

    def coverage(sites):
        covered = set().union(*(masks[site] for site in sites))
        return sum(weights[i] for i in sorted(covered)) / sum(weights)

    return coverage(plan), [coverage([s for s in plan if s != lost]) for lost in plan]


def main(check):
    published = json.loads((PROJECT / "outputs/results.json").read_text())
    strategies = published["location_allocation"]["strategies"]
    source_count, raw = load_spatial_tracts(PROJECT)
    scored = _score_composite_need(raw, missing_fill=None)
    coords = {row["geoid"]: (row["latitude"], row["longitude"]) for row in raw}
    centers = [r["geoid"] for r in sorted(scored, key=lambda row: -row["composite_need"])[:100]]
    baseline = strategies["composite-equity"]["hub_geoids"]
    published_sites = {s for item in strategies.values() for s in item["hub_geoids"]}
    weights = [r["population"] * max(0, r["composite_need"]) for r in scored]
    distances = {
        s: [_haversine(coords[s], coords[r["geoid"]]) for r in scored]
        for s in set(centers) | published_sites
    }

    def catchments(radius):
        return {
            s: {i for i, d in enumerate(ds) if d <= radius and weights[i] > 0}
            for s, ds in distances.items()
        }

    masks = catchments(10)

    @lru_cache(maxsize=None)
    def score(sites):
        # Memoize portfolios common to multiple swap-and-outage configurations.
        covered = set().union(*(masks[site] for site in sites))
        return sum(weights[i] for i in sorted(covered)) / sum(weights)

    original_intact = score(tuple(sorted(baseline)))
    # Enumerate the baseline plus every replacement of one selected site by one unused candidate.
    options = {tuple(sorted(baseline))}
    for old in baseline:
        for new in set(centers) - set(baseline):
            options.add(tuple(sorted((set(baseline) - {old}) | {new})))

    def worst(plan):
        return min(score(tuple(s for s in plan if s != lost)) for lost in plan)

    eligible = [p for p in options if score(p) >= 0.95 * original_intact]
    best = min(eligible, key=lambda p: (-worst(p), -score(p), p))
    plans = {key: value["hub_geoids"] for key, value in strategies.items()}
    plans["outage-aware-one-swap"] = list(best)
    rows = []
    for radius in (5, 10, 15):
        alternate_masks = catchments(radius)
        for name, plan in plans.items():
            intact, outages = score_plan(plan, alternate_masks, weights)
            if (
                radius == 10
                and name in strategies
                and abs(intact - strategies[name]["need_coverage"]) > 1e-10
            ):
                raise AssertionError(f"Published coverage mismatch for {name}")
            for lost, remaining in zip(plan, outages, strict=True):
                rows.append(
                    dict(
                        radius_km=radius,
                        plan=name,
                        sites="|".join(plan),
                        closed_site=lost,
                        intact_need_share=round(intact, 9),
                        remaining_need_share=round(remaining, 9),
                    )
                )
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    search = dict(
        scoreable_tracts=len(scored),
        source_tracts=source_count,
        eligible_tracts=len(raw),
        options=len(options),
        admissible=len(eligible),
        intact_retention_floor=0.95,
        design_radius_km=10,
    )
    for name, value in (
        ("closures.csv", stream.getvalue()),
        ("search.json", json.dumps(search, indent=2) + "\n"),
    ):
        p = HERE / name
        if check:
            if p.read_text() != value:
                raise SystemExit(f"Rebuild mismatch for {name}")
        else:
            p.write_text(value)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
