# Can five sites withstand two closures?

15,504 plans · 20 candidates · 5 sites

After the worst pair of closures, a plan protecting 95% of the best intact ACS score covers 28.61% of weighted transport need at 10 km. The one-swap plan covers 16.78%.

![Transport need after two closures, Coverage remaining (%)](comparison.svg)

Relaxing the floor to 90% raises the two-closure ACS score but reduces the CDC result to 27.19% at 10 km. Demand definitions change the ranking.

[Interactive comparison](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/stress.html) · [CDC PLACES 2025](https://data.cdc.gov/d/yjkw-uj5s) · [Replay](replay.py) · [All results](results.json)

## How the comparison works

1. Take the union of the four prior five-site plans, then add the eight highest-ranked unselected complete-case tracts by ACS composite need. Search every five-site combination within those 20 locations. Evaluate all five individual closures and all ten pairs at 10 km.
2. Intact maximises normal coverage. One and Two maximise the minimum coverage remaining after one or two closures. The percentage sets a floor relative to the best intact ACS score. Break ties by intact coverage and then tract ID. A cached union counts each tract once.
3. Freeze choices before scoring 1,597 CDC tracts by transport hardship prevalence times adult population. Compare against the design from 1,495 ACS complete cases. This previously examined second measure tests a proxy at fixed radii. Actual use, driving times and locations outside the pool remain untested.

[ACS design inputs](../site-continuity/) · [CDC extract and digest](../external-transport/) · [Site IDs and Pareto points](results.json)

Run from the repository root.

```sh
python examples/real-data-cases/projects/spatial-equity-planning/closure-frontier/replay.py --check
```

## Results by condition

### 10 km

One or Two counts closures in the design. The percentage is the minimum share of optimal intact coverage. Each plan loses its own worst pair. The sites remain fixed across transport comparisons.

| Comparison | All open | One closed | Two closed |
|---|---:|---:|---:|
| Original | 43.79 | 23.30 | 16.29 |
| One swap | 41.44 | 34.44 | 16.78 |
| Intact | 44.09 | 28.41 | 16.78 |
| One at 98% | 41.44 | 34.44 | 16.78 |
| One at 95% | 41.44 | 34.44 | 16.78 |
| Two at 95% | 41.54 | 34.54 | 28.61 |
| Two at 90% | 39.47 | 32.46 | 27.19 |

### 5 km

One or Two counts closures in the design. The percentage is the minimum share of optimal intact coverage. Each plan loses its own worst pair. The sites remain fixed across transport comparisons.

| Comparison | All open | One closed | Two closed |
|---|---:|---:|---:|
| Original | 22.67 | 13.24 | 9.34 |
| One swap | 23.38 | 18.72 | 10.56 |
| Intact | 25.54 | 14.41 | 10.50 |
| One at 98% | 23.38 | 18.72 | 10.56 |
| One at 95% | 23.38 | 18.72 | 10.56 |
| Two at 95% | 24.77 | 16.98 | 11.51 |
| Two at 90% | 22.93 | 19.03 | 11.51 |

### 15 km

One or Two counts closures in the design. The percentage is the minimum share of optimal intact coverage. Each plan loses its own worst pair. The sites remain fixed across transport comparisons.

| Comparison | All open | One closed | Two closed |
|---|---:|---:|---:|
| Original | 53.46 | 33.29 | 20.42 |
| One swap | 50.38 | 42.05 | 20.42 |
| Intact | 53.44 | 44.98 | 20.42 |
| One at 98% | 50.38 | 42.05 | 20.42 |
| One at 95% | 50.38 | 42.05 | 20.42 |
| Two at 95% | 48.59 | 40.26 | 34.36 |
| Two at 90% | 45.37 | 37.04 | 31.14 |

### ACS design

One or Two counts closures in the design. The percentage is the minimum share of optimal intact coverage. Each plan loses its own worst pair. The intact floor applies to this measure only.

| Comparison | All open | One closed | Two closed |
|---|---:|---:|---:|
| Original | 79.25 | 26.42 | 16.93 |
| One swap | 78.55 | 69.06 | 20.09 |
| Intact | 79.68 | 39.28 | 20.09 |
| One at 98% | 78.55 | 69.06 | 20.09 |
| One at 95% | 78.55 | 69.06 | 20.09 |
| Two at 95% | 76.09 | 66.60 | 49.90 |
| Two at 90% | 75.53 | 66.04 | 59.05 |
