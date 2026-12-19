"""Exact shared closure budgets for the frozen eight-jurisdiction PLACES evaluation."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from decimal import Decimal
from itertools import combinations
from math import atan2, comb, cos, lcm, radians, sin, sqrt
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from transfer import prepare
from transfer.prepare import HERE, STATES

RADII = (5, 10, 15)
OUT = HERE / "shared.json"
SITE = HERE.parent / "demo" / "shared.json"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def distance(a, b):
    """Great-circle distance in km, with the same 6,371 km sphere as the original."""
    x1, y1 = map(radians, a)
    x2, y2 = map(radians, b)
    h = sin((x2 - x1) / 2) ** 2 + cos(x1) * cos(x2) * sin((y2 - y1) / 2) ** 2
    return 12742 * atan2(sqrt(h), sqrt(1 - h))


def burden(adults, percent):
    # One tenth of one percent multiplied by the adult population. No float ties.
    tenths = Decimal(str(percent)) * 10
    require(
        type(adults) is int and adults >= 0 and tenths == int(tenths) and 0 <= tenths <= 1000,
        "Invalid population or PLACES precision",
    )
    return adults * int(tenths)


def verify_locked_inputs(folder):
    """Rebuild both compact ledgers in isolation with the original source-lock checks."""
    with TemporaryDirectory() as directory:
        dest = Path(directory)
        (dest / "data/processed").mkdir(parents=True)
        (dest / "sources.json").write_bytes((HERE / "sources.json").read_bytes())
        original = prepare.HERE
        try:
            prepare.HERE = dest
            prepare.prepare(folder)
        finally:
            prepare.HERE = original
        for name in ("data/processed/analysis.csv", "places.json"):
            require(
                (dest / name).read_bytes() == (HERE / name).read_bytes(), "Changed source ledger"
            )


def load():
    archive = (HERE / "results.json").read_bytes()
    prior = json.loads(archive)
    acs = HERE / "data/processed/analysis.csv"
    places = HERE / "places.json"
    for path in (acs, places):
        require(
            hashlib.sha256(path.read_bytes()).hexdigest() == prior["inputs"][path.name],
            "Planning or evaluation inputs changed",
        )
    with acs.open() as f:
        coords = {
            r["geoid"]: (float(r["latitude"]), float(r["longitude"])) for r in csv.DictReader(f)
        }
    # All selected sites come from the earlier ACS-only solve.
    plans = []
    rows = {r["state"]: r for r in prior["rows"]}
    for idx in range(3):
        network = {}
        for key, row in rows.items():
            sites = row["policies"][idx]["sites"]
            require(
                len(set(sites)) == len(sites) == 5 and set(sites) <= set(row["pool"]), "Bad plan"
            )
            for site in sites:
                require(STATES[site[:2]] == key and site not in network, "Unmatched site")
                network[site] = (key, coords[site])
        require(len(network) == 40, "Expected forty distinct sites")
        plans.append(network)
    records = json.loads(places.read_text())
    demand = {}
    require(
        set(records) == set(rows) | {"VT"}
        and all(v[-1] is None for v in records["VT"])
        and len(records["VT"]) == 192,
        "Different availability",
    )
    for area, row in rows.items():
        raw = records[area]
        require(
            all(STATES[r[0][:2]] == area for r in raw)
            and len({r[0] for r in raw}) == len(raw) == row["places"],
            "Different tracts",
        )
        demand[area] = [((x, y), burden(n, p)) for _, x, y, n, p in raw]
    require(sum(map(len, demand.values())) == 4336, "Unexpected tract count")
    return prior, plans, demand, hashlib.sha256(archive).hexdigest()


def incidence(plan, demand):
    """Each tract contributes once to the tuple of sites reaching it, including the empty set."""
    out = {
        (r, b): {area: Counter() for area in demand}
        for r in RADII
        for b in ("local", "cross_border")
    }
    for area, records in demand.items():
        for point, weight in records:
            nearby = [
                (site, owner, distance(point, location))
                for site, (owner, location) in sorted(plan.items())
            ]
            for r in RADII:
                links = [(s, a) for s, a, d in nearby if d <= r]
                out[r, "local"][area][tuple(s for s, a in links if a == area)] += weight
                out[r, "cross_border"][area][tuple(s for s, _ in links)] += weight
    return out


def weighted(atoms, equal):
    totals = {area: sum(values.values()) for area, values in atoms.items()}
    require(all(t > 0 for t in totals.values()), "Undefined regional denominator")
    common = lcm(*totals.values())
    combined = Counter()
    for area, values in atoms.items():
        factor = common // totals[area] if equal else 1
        for mask, amount in values.items():
            combined[mask] += factor * amount
    return combined


def solve(atoms, owners):
    """Score every feasible zero, singleton and pair. Keep ties exact before presentation."""
    sites = sorted(owners)
    total = sum(atoms.values())
    intact = total - atoms[()]
    require(total > 0 and len(sites) >= 2 and min(atoms.values()) >= 0, "Invalid demand grid")
    require(
        all(tuple(sorted(set(m))) == m and set(m) <= owners.keys() for m in atoms),
        "Unknown, duplicate or unsorted candidate site",
    )
    outcomes = {(): 0}
    for site in sites:
        outcomes[site,] = atoms[site,]
    for a, b in combinations(sites, 2):
        outcomes[a, b] = outcomes[a,] + outcomes[b,] + atoms[a, b]
    require(len(outcomes) == 1 + len(sites) + comb(len(sites), 2), "Not all outages evaluated")
    worst = {}
    for k in range(3):
        choices = [s for s in outcomes if len(s) <= k]
        lost = max(outcomes[s] for s in choices)
        ties = [s for s in choices if outcomes[s] == lost]
        chosen = ties[0]  # fewest sites first, then lexicographic tract code
        check = sum(w for mask, w in atoms.items() if mask and not set(mask) <= set(chosen))
        require(intact - lost == check, "Exhaustive loss disagrees with witness")
        worst[str(k)] = {
            "coverage": round(100 * check / total, 6),
            "loss_pp": round(100 * lost / total, 6),
            "ties": len(ties),
            "sites": list(chosen),
            "areas": [owners[s] for s in chosen],
        }
    return worst


def local_curve(values, sites):
    """Second route to the guarantee. Directly rescore each surviving local subset."""
    return [
        min(
            sum(w for mask, w in values.items() if set(mask) - set(drop))
            for drop in combinations(sites, k)
        )
        for k in range(3)
    ]


def allocate(curves):
    """Minimum remaining burden at every budget under a two-closure cap per jurisdiction."""
    best = [0]
    for curve in curves:
        updated = [None] * (len(best) + len(curve) - 1)
        for existing, amount in enumerate(best):
            for k, local in enumerate(curve):
                pos = existing + k
                if updated[pos] is None or updated[pos] > amount + local:
                    updated[pos] = amount + local
        best = updated
    return best


def certify(atoms, owners, equal, targets, witnesses):
    totals = {area: sum(values.values()) for area, values in atoms.items()}
    common = lcm(*totals.values())
    curves = []
    for area, values in atoms.items():
        sites = sorted(s for s in owners if owners[s] == area)
        require(
            all(set(mask) <= set(sites) for mask in values), "Local proof requires separate regions"
        )
        remaining = local_curve(values, sites)
        require(
            [round(100 * x / totals[area], 5) for x in remaining] == targets[area],
            "Archived regional result changed",
        )
        factor = common // totals[area] if equal else 1
        curves.append([x * factor for x in remaining])
    denominator = common * len(totals) if equal else sum(totals.values())
    remaining = allocate(curves)
    # Exact equality in common integer units before any rounding to percentages.
    combined = weighted(atoms, equal)
    require(sum(combined.values()) == denominator, "Different denominators")
    for key, item in witnesses.items():
        closed = set(item["sites"])
        left = sum(v for mask, v in combined.items() if set(mask) - closed)
        require(left == remaining[int(key)], "Best witness fails the allocation certificate")
    return [round(100 * v / denominator, 6) for v in remaining]


def compute():
    prior, plans, demand, digest = load()
    panels = []
    for i, plan in enumerate(plans):
        owners = {s: k for s, (k, _) in plan.items()}
        for (radius, access), atoms in incidence(plan, demand).items():
            targets = {row["state"]: row["policies"][i][str(radius)] for row in prior["rows"]}
            ref = round(mean(x[2] for x in targets.values()), 5)
            require(ref == prior["macro"][str(radius)][i], "Different published mean")
            for equal in (True, False):
                values = weighted(atoms, equal)
                result = solve(values, owners)
                item = {
                    "method": prior["methods"][i],
                    "radius": radius,
                    "access": access,
                    "weight": "equal" if equal else "pooled",
                    "budget": result,
                }
                if access == "local":
                    curve = certify(atoms, owners, equal, targets, result)
                    require(
                        curve[:3] == [v["coverage"] for v in result.values()],
                        "Global search disagrees with local allocation proof",
                    )
                    item["capped_curve"] = curve
                    if equal:
                        require(abs(curve[-1] - ref) < 0.000011, "Incompatible rounding")
                        item["published"] = ref
                panels.append(item)
    return {
        "archive_sha256": digest,
        "inputs": prior["inputs"],
        "methods": prior["methods"],
        "regions": list(demand),
        "omitted": prior["omitted"],
        "tracts": sum(map(len, demand.values())),
        "sites": 40,
        "outages_per_panel": 821,
        "panels": panels,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--source-dir", type=Path, help="Optional directory of the locked ACS and CDC files"
    )
    args = parser.parse_args()
    if args.source_dir:
        verify_locked_inputs(args.source_dir)
        print("Verified both extracts from the locked source files.")
    report = compute()
    text = json.dumps(report, indent=2, allow_nan=False) + "\n"
    for path in OUT, SITE:
        if args.check:
            require(path.read_text() == text, "Rebuild the network outputs")
        else:
            path.write_text(text)
    print("Verified 36 panels, all 821 closure sets each, and 18 independent allocation curves.")


if __name__ == "__main__":
    main()
