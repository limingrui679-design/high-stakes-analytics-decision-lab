# Two closures in one network or two in every region?

**With two closures anywhere among 40 sites, the three-radius plan retains 45.65% of regional need at 10 km.** The two-loss plan is close at 45.51%. Pool all transportation need first and the original intact plan leads at 39.76%. The preferred design depends on whose coverage the planner intends to protect.

[Compare closure budgets](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/transfer.html#shared) · [Pooled comparison](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/transfer.html?weight=pooled#shared) · [Original local study](README.md) · [Network output](shared.json) · [Replay](shared.py)

## Two distinct decisions

The original **28.70%** applies to the two-loss plan when each of eight jurisdictions suffers its own worst pair of closures. That allows 16 sites to close. The new comparison caps closures across all eight jurisdictions combined. Site choices and transportation need stay fixed, so the difference between 28.70% and 45.51% reflects the scenario alone.

| Frozen design · 10 km | All open | One shared loss | Two shared losses | Worst pair of regions | Two losses per region |
|---|---:|---:|---:|---|---:|
| Intact | 53.34% | 46.47% | 43.15% | Delaware + Rhode Island | 24.77% |
| Two losses | 52.96% | 51.12% | 45.51% | Rhode Island twice | 28.70% |
| Three radii | 52.60% | 50.49% | 45.65% | Rhode Island twice | 28.52% |

These are equal-weight means of the eight regional coverage percentages. Service stays inside each jurisdiction. Each design faces its own worst combination of failed sites under the same budget. All three use five hypothetical sites per region, fixed by the earlier ACS search. The new calculation compares their performance without reselecting sites using CDC outcomes.

## Which denominator should guide the decision?

A tract’s need equals its adult population times the CDC PLACES prevalence of transportation hardship. Equal weighting gives the same influence to each region. Pooling divides the sum of covered need by total need across all regions. The base case limits a tract to sites in its home jurisdiction. A second scenario allows any of the 40 sites within the given radius to serve it.

| Radius | Eligible sites | Weight | Intact | Two losses | Three radii |
|---|---|---|---:|---:|---:|
| 5 km | Home region | Equal regions | 22.965% | 30.239% | 30.283% |
| 5 km | Home region | Pooled need | 20.534% | 22.355% | 23.855% |
| 10 km | Home region | Equal regions | 43.155% | 45.513% | 45.653% |
| 10 km | Home region | Pooled need | 39.759% | 39.481% | 38.952% |
| 10 km | Across borders | Equal regions | 43.340% | 45.652% | 45.782% |
| 10 km | Across borders | Pooled need | 40.036% | 39.806% | 39.249% |
| 15 km | Home region | Equal regions | 53.566% | 53.007% | 56.108% |
| 15 km | Home region | Pooled need | 48.268% | 47.726% | 47.382% |

All rows allow at most two closures across the network. At 10 km the worst pair under pooling lies in Maryland for all three plans. Allowing cross-border service preserves the difference in rankings between the two denominators. The 0.14-point regional advantage of the three-radius plan over the two-loss plan is small. These are deterministic scenario scores under fixed inputs. PLACES models prevalence, and straight-line proximity leaves travel conditions and service capacity unmeasured.

## Exact enumeration and independent checks

1. **Freeze the plans.** The [original replay](replay.py) uses 2023 ACS inputs to search 15,504 five-site subsets of each 20-site pool. The two closure-aware plans retain at least 95% of the highest intact ACS score at 10 km. The network evaluation reads these saved site choices before opening the external outcome ledger. Vermont has no eligible prevalence on any of its 192 rows, leaving eight jurisdictions and 4,336 PLACES tracts.
2. **Group demand by the exact set of sites that can serve it.** Empty sets contribute only to the denominator. With two sites down, a tract loses service only if its entire nonempty set is among those sites. The loss from closing A and B equals the need served only by A, plus only by B, plus only by the pair. This last term can make a pair more damaging than the two largest individual losses. Each tract counts once even when it can cross a border.
3. **Evaluate every admissible set.** One intact case, 40 singles and 780 pairs give 821 possibilities per panel. Integer arithmetic retains the published tenths of a percentage point in prevalence. The equal-region calculation uses a common multiple of regional denominators before comparing losses. A tie selects fewer closures, then the lexicographically first tract combination. The output records every tie count and one maximizing witness. Distances use the original 6,371 km spherical Earth and the inclusive radius.
4. **Check by a separate allocation calculation.** With home-region service, directly sum surviving coverage over each region’s zero-, one- and two-site losses. To add another region at total budget b, minimize the sum of its local residual at k and the previous regions’ residual at b minus k for k from zero to min(2,b). Coverage cannot rise when an extra site closes. The minimum for each exact count therefore solves the corresponding upper limit. The first three budgets match the global witnesses in exact integer units before rounding. At 16, every region loses two sites. The equal-region result recovers the original mean up to its prior five-decimal regional rounding.
5. **Test cross-border coverage separately.** With shared catchments, decomposing by region would double-count some tracts. The search directly enumerates all 821 sets. [Independent tests](test_shared.py) rebuild the outcomes as exact fractions using surviving-site bit masks, for all 36 combinations of design, radius, access and weighting.

## Reproduce

From the repository root with Python 3.11 or newer, run the original ACS fit and then the network replay. Both use the standard library. The JSON download in the explorer must match the result file byte for byte.

```sh
python transfer/replay.py --check
python -m transfer.shared --check
python -m unittest transfer.test_shared
node --test transfer/shared.test.cjs
```

For the upstream check, save the five Census tables and nine CDC responses under the names in the [source lock](sources.json). The 2023 Census Gazetteer is already in the repository. The following command verifies all 15 file digests and rebuilds both compact inputs in a temporary directory without overwriting either ledger.

```sh
python -m transfer.shared --source-dir /path/to/locked-files --check
```

The [aggregate file](shared.json) lists coverage and losses in percentage units. The capped curve covers budgets 0–16 only for home-region service. Its final point can differ in the last decimal from the published score because the original averaged rounded regional percentages. All locations denote modeled tract centroids.
