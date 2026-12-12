# Five sites, one closure

This analysis asks which one-site replacement would give the existing Massachusetts composite-need plan better coverage if any one of five sites closed. It uses 2019–2023 American Community Survey tract data and the original study's [source manifest](../source-manifest.json), [scoring and location model](../PROJECT.md), and [published plans](../outputs/results.json).

## Search and comparison

Of 1,597 tracts passing the geographic and population checks, 1,495 have a complete rent-to-income proxy. Composite need standardizes poverty, transit use and rent-to-income across these complete cases, weighted 50%, 30% and 20%. The covered share divides the sum of population times positive composite score in covered tracts by the same sum across the complete sample. This quantity is an index of modeled need.

At the original 10 km design radius, enumerate the published five-site portfolio and every one-for-one swap with an unused site among the 100 highest-scoring candidate tracts. Of 476 unique portfolios, 252 retain at least 95% of the original plan's intact coverage. Among those, maximize coverage under the worst of the five possible single closures. Break ties by intact coverage and then tract code. This is an exact search over the one-swap neighbourhood. A global search over all possible five-site portfolios would answer a wider question.

The original three plans' full-service coverage values are recomputed from the raw measures and checked against their published results. Freeze the chosen sites and re-evaluate at 5 and 15 km. Across those radii the worst-closure share is respectively 39.7% and 71.3% with the swapped site, versus 18.2% and 38.5% for the original composite plan. All radii use the same observed geography. Outages and catchment rules are scenarios. Building fitness, route times and service capacity remain local inputs.

[All 60 scenario outcomes, site IDs and intact benchmarks](closures.csv) · [Search counts](search.json) · [Algorithm](replay.py)

```sh
python examples/real-data-cases/projects/spatial-equity-planning/site-continuity/replay.py --check
```

Use the same command without `--check` to regenerate outputs. The optional `plot.py` renders the figure with Matplotlib.
