# Which two sites should receive backup capacity?

In the two-loss design, assigning backups to the two biggest single-site risks leaves **45.51%** of average regional need covered under a joint outage. Planning for the worst remaining pair raises this to **49.31%**. Both strategies use two backups. The difference comes from protecting shared catchments.

[Interactive comparison](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/transfer.html#backup) · [36 comparisons and outage witnesses](backup.json) · [Source locks](sources.json)

## The decision

Keep all 40 sites selected in the [ACS study](README.md). Two sites can each receive one standby unit that keeps that site open. Any two of the remaining 38 can then close. In each scenario choose backups with **only 2023 ACS poverty counts** at the 4,380 tracts in the eight participating jurisdictions. Then freeze both choices and measure covered transportation need on 4,336 [CDC PLACES tracts](SHARED.md).

| Original design | No backup | Largest individual risks | Joint protection | Best with hindsight |
|---|---:|---:|---:|---:|
| Intact | 43.15% | 49.10% | 49.10% | 49.10% |
| Two losses | 45.51% | 45.51% | 49.31% | 49.31% |
| Three radii | 45.65% | 45.65% | 48.99% | 48.99% |

These rows use 10 km, home-region service and equal weight per region. In the middle row, individual losses point to Connecticut and New Hampshire. The vulnerable pair in Rhode Island remains exposed. Joint protection backs up one site in Delaware and one in Rhode Island. All four ACS-optimal choices for this row yield the same PLACES coverage.

Across three designs, three radii, two weighting schemes and two service rules, joint protection beats the single-site ranking in 18 configurations and ties in 18. All 18 gains survive the least favorable tie break on the ACS objective. In 12 of 36 comparisons a planner who saw PLACES before choosing backups could do better. These settings share inputs and are sensitivity comparisons. Backup reliability is assumed, distances use tract centers, and observed service use is unknown.

## Exact comparison

A tract reachable from just one site is lost when that site closes. A tract with exactly two options is lost only when both close together. Score all 780 closure pairs using those two terms. For every one of the 780 possible backup pairs, the first disjoint outage in descending order of loss gives the worst remaining outcome among 703 possibilities. Smaller tract codes resolve ties. Equal-region comparisons use common-denominator integers.

The verifier recomputes losses from surviving catchments. For an independent optimality test, draw an edge for every outage pair whose loss exceeds a proposed bound. Protection is feasible precisely when two sites touch every edge. Test both endpoints of any one edge and intersect the remaining edges for the second site. Repeating the test at the bound (including ties) proves that no two sites can do strictly better. We also replay the unprotected case against the original network study, check the transported choices directly, and test 60 small games plus fixed counterexamples.

```sh
python -m transfer.backup --check
python -m unittest transfer.test_backup
```

The [script](backup.py) rebuilds the comparison with standard Python. Run without `--check` to regenerate both JSON copies.
