"""Place two backups before any two unprotected sites close. Integer losses throughout."""

import argparse
import csv
import hashlib
import json
from itertools import combinations

from transfer import shared
from transfer.prepare import HERE, STATES
from transfer.shared import require


def solve(sites, weights):
    # A tract reached by three sites cannot be stranded by two failures.
    nodes = sorted(sites)
    require(
        len(nodes) >= 4
        and all(
            w >= 0 and tuple(sorted(set(m))) == m and set(m) <= set(nodes)
            for m, w in weights.items()
        ),
        "Invalid catchment",
    )
    pairs = list(combinations(nodes, 2))
    alone = {i: weights.get((i,), 0) for i in nodes}
    losses = {(a, b): alone[a] + alone[b] + weights.get((a, b), 0) for a, b in pairs}
    order = sorted(pairs, key=lambda p: -losses[p])

    def worst(protect):
        return next(p for p in order if p[0] not in protect and p[1] not in protect)

    witnesses = {p: worst(p) for p in [(), *pairs]}
    harm = {p: losses[j] for p, j in witnesses.items()}
    minimum = min(harm[p] for p in pairs)
    winners = [p for p in pairs if harm[p] == minimum]
    singles = tuple(sorted(sorted(nodes, key=lambda i: -alone[i])[:2]))
    return winners, singles, harm, witnesses


def verify(sites, weights, result):
    # Directly intersect tract access sets with all surviving sites, bypassing
    # the one-site plus two-site formula. Then use a separate vertex-cover test.
    winners, _, harm, witness = result
    nodes = set(sites)
    pairs = list(combinations(sorted(nodes), 2))
    masks = [(set(m), w) for m, w in weights.items() if m]
    val = {p: sum(w for mask, w in masks if not (mask & (nodes - set(p)))) for p in pairs}
    for p in harm:
        require(not set(witness[p]) & set(p) and val[witness[p]] == harm[p], "Invalid witness")

    # To beat the proposed worst loss one must cover every edge of that
    # weight or higher. Any cover must contain an endpoint of the first edge.
    def covers(edges):
        if not edges:
            return set(pairs)
        out = set()
        for first in edges[0]:
            remaining = [set(p) for p in edges if first not in p]
            for other in set.intersection(*remaining) if remaining else nodes - {first}:
                out.add(tuple(sorted((first, other))))
        return out

    cap = harm[winners[0]]
    require(not covers([p for p in pairs if val[p] >= cap]), "Strictly better defense")
    require(covers([p for p in pairs if val[p] > cap]) == set(winners), "Missed tie")
    for chosen in {(), *winners, result[1]}:
        require(
            max(v for p, v in val.items() if not set(p) & set(chosen)) == harm[chosen], "Not worst"
        )
    return val


def train():
    prior = json.loads((HERE / "results.json").read_bytes())
    source = HERE / "data/processed/analysis.csv"
    require(
        hashlib.sha256(source.read_bytes()).hexdigest() == prior["inputs"]["analysis.csv"],
        "ACS changed",
    )
    with source.open() as f:
        rows = list(csv.DictReader(f))
    poverty = {r["state"]: [] for r in prior["rows"]}
    for row in rows:
        state = STATES[row["geoid"][:2]]
        if state in poverty:
            point = (float(row["latitude"]), float(row["longitude"]))
            poverty[state].append((point, int(row["poverty_count"])))
    require(sum(map(len, poverty.values())) == 4380, "ACS availability")
    coords = {r["geoid"]: (float(r["latitude"]), float(r["longitude"])) for r in rows}
    frozen = {}
    for idx, name in enumerate(prior["methods"]):
        net = {
            i: (r["state"], coords[i]) for r in prior["rows"] for i in r["policies"][idx]["sites"]
        }
        inc = shared.incidence(net, poverty)
        for (radius, service), count in inc.items():
            for weight in ["equal", "pooled"]:
                w = shared.weighted(count, weight == "equal")
                result = solve(net, w)
                verify(net, w, result)
                frozen[name, radius, service, weight] = (net, result[0], result[1])
    return frozen


def evaluate():
    locked = train()
    prior, networks, demand, _ = shared.load()
    reference = json.loads((HERE / "shared.json").read_bytes())["panels"]
    cases = []
    for name, plan in zip(prior["methods"], networks, strict=True):
        for (radius, access), values in shared.incidence(plan, demand).items():
            for weight in ["equal", "pooled"]:
                net, winners, single = locked[name, radius, access, weight]
                require(net == plan, "Network changed")
                counts = shared.weighted(values, weight == "equal")
                total = sum(counts.values())
                intact = total - counts[()]
                score = solve(net, counts)
                value = verify(net, counts, score)
                ideals, _, harm, witness = score
                # Independently check each transported defense, including all training ties.
                for pair in [single, *winners]:
                    require(
                        harm[pair] == max(v for p, v in value.items() if not set(p) & set(pair)),
                        "Different transported score",
                    )

                def pct(x, den=total):
                    return round(100 * x / den, 6)

                configs = {
                    "baseline": (),
                    "top_single_losses": single,
                    "joint": winners[0],
                    "retrospective": ideals[0],
                }
                stats = {
                    k: dict(
                        backup=list(p),
                        outage=list(witness[p]),
                        coverage=pct(intact - harm[p]),
                        gain_pp=pct(harm[()] - harm[p]),
                    )
                    for k, p in configs.items()
                }
                ref = next(
                    p
                    for p in reference
                    if (p["method"], p["radius"], p["access"], p["weight"])
                    == (name, radius, access, weight)
                )
                require(stats["baseline"]["coverage"] == ref["budget"]["2"]["coverage"], "Baseline")
                ties = [pct(intact - harm[p]) for p in winners]
                cases.append(
                    dict(
                        method=name,
                        radius=radius,
                        access=access,
                        weight=weight,
                        acs_optima=len(winners),
                        coverage_range=[min(ties), max(ties)],
                        results=stats,
                    )
                )
    return cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    out = HERE / "backup.json"
    web = HERE.parent / "demo" / "backup.json"
    result = evaluate()
    if parser.parse_args().check:
        require(json.loads(out.read_text()) == result, "Replay mismatch")
        require(web.read_bytes() == out.read_bytes(), "Demo mismatch")
    else:
        out.write_text(json.dumps(result, indent=2) + "\n")
        web.write_bytes(out.read_bytes())
    print(len(result), "panels verified against both sources")
