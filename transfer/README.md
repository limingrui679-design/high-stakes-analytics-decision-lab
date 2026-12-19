# Which sites still cover demand after two closures?

8 jurisdictions · 4,336 PLACES tracts · 15,504 plans each

At 10 km, closing two sites in each of eight jurisdictions leaves the intact plan covering 24.77% of regional need and the two-loss plan covering 28.70%. Three jurisdictions gain and five tie.

[**What if only two sites close across all 40?**](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/transfer.html#shared) With equal weight per region, the three-radius plan leads at 45.65%, just ahead of the two-loss plan at 45.51%. Pool all modeled need and the intact plan leads at 39.76%. [Compare all 821 closure sets per plan](SHARED.md).

![Coverage after the worst two closures, Adult need covered (%)](comparison.svg)

Protecting three distances raises coverage at 15 km to 37.23%, with a small drop at 10 km. At 10 km, Rhode Island gains 10.03 points over the single-radius rule while DC loses 7.17. Distances are straight-line proxies.

[Interactive comparison](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/transfer.html) · [CDC PLACES](https://data.cdc.gov/d/yjkw-uj5s) · [Replay](replay.py) · [All results](results.json)

## How the comparison works

1. Recompute the existing poverty, transit and rent index within each jurisdiction using 2023 ACS complete cases. Start with ten greedy sites and add high-need candidates to reach twenty.
2. Search every five-site subset. Keep at least 95% of the best intact 10 km ACS score for both closure rules. The three-radius rule maximises the worst share of attainable two-loss coverage at 5, 10 and 15 km.
3. Freeze the sites before scoring adult population times CDC’s estimated prevalence of transportation barriers. Take the minimum over all ten closure pairs. Each jurisdiction gets one vote. Vermont lacks the measure on all 192 rows.

[Source lock](sources.json) · [ACS inputs](data/processed/analysis.csv) · [PLACES inputs](places.json) · [Original Massachusetts comparison](../examples/real-data-cases/projects/spatial-equity-planning/closure-frontier/)

To rebuild the compact extracts, download the source-lock URLs under the listed filenames into one directory. The Census Gazetteer is already in the repository. Run `python transfer/prepare.py INPUT_DIRECTORY` then check the replay. PLACES fields are tract, latitude, longitude, adult population and prevalence in percent. The transfer tests a planning rule. Facility locations and closures are scenarios, and PLACES is a modelled proxy.

Run from the repository root.

```sh
python transfer/replay.py --check
```

## Results by condition

### 10 km · region means

Each row holds the sites fixed across radii. The range omits one jurisdiction at a time.

| Comparison | Mean (%) | Omission range (%) |
|---|---:|---:|
| Intact | 24.77 | 16.44–26.73 |
| Two losses | 28.70 | 18.90–31.23 |
| Three radii | 28.52 | 19.72–31.20 |

### 5 km · region means

Each row holds the sites fixed across radii. The range omits one jurisdiction at a time.

| Comparison | Mean (%) | Omission range (%) |
|---|---:|---:|
| Intact | 11.16 | 7.83–12.04 |
| Two losses | 16.04 | 9.21–17.57 |
| Three radii | 16.00 | 10.54–17.49 |

### 15 km · region means

Each row holds the sites fixed across radii. The range omits one jurisdiction at a time.

| Comparison | Mean (%) | Omission range (%) |
|---|---:|---:|
| Intact | 31.31 | 21.50–33.89 |
| Two losses | 34.89 | 25.59–37.98 |
| Three radii | 37.23 | 28.26–40.80 |

### CT · 10 km

819 ACS design tracts and 876 PLACES evaluation tracts. 84 plans pass the floor.

| Comparison | Intact | One lost | Two lost |
|---|---:|---:|---:|
| Intact | 49.43 | 34.72 | 23.07 |
| Two losses | 49.43 | 34.72 | 23.07 |
| Three radii | 48.20 | 34.74 | 23.08 |

### DE · 10 km

230 ACS design tracts and 257 PLACES evaluation tracts. 380 plans pass the floor.

| Comparison | Intact | One lost | Two lost |
|---|---:|---:|---:|
| Intact | 63.81 | 37.28 | 18.11 |
| Two losses | 64.98 | 54.00 | 33.79 |
| Three radii | 62.63 | 45.80 | 33.79 |

### DC · 10 km

194 ACS design tracts and 206 PLACES evaluation tracts. 14,832 plans pass the floor.

| Comparison | Intact | One lost | Two lost |
|---|---:|---:|---:|
| Intact | 97.26 | 84.61 | 83.06 |
| Two losses | 100.00 | 100.00 | 97.26 |
| Three radii | 100.00 | 97.26 | 90.09 |

### ME · 10 km

382 ACS design tracts and 400 PLACES evaluation tracts. 216 plans pass the floor.

| Comparison | Intact | One lost | Two lost |
|---|---:|---:|---:|
| Intact | 26.24 | 17.52 | 11.11 |
| Two losses | 26.24 | 17.52 | 11.11 |
| Three radii | 26.21 | 17.49 | 11.08 |

### MD · 10 km

1,375 ACS design tracts and 1,458 PLACES evaluation tracts. 128 plans pass the floor.

| Comparison | Intact | One lost | Two lost |
|---|---:|---:|---:|
| Intact | 47.83 | 36.21 | 24.03 |
| Two losses | 47.83 | 36.21 | 24.03 |
| Three radii | 46.11 | 35.71 | 23.34 |

### NH · 10 km

330 ACS design tracts and 347 PLACES evaluation tracts. 735 plans pass the floor.

| Comparison | Intact | One lost | Two lost |
|---|---:|---:|---:|
| Intact | 36.98 | 22.45 | 12.17 |
| Two losses | 38.55 | 24.03 | 13.74 |
| Three radii | 36.18 | 21.65 | 11.37 |

### RI · 10 km

236 ACS design tracts and 246 PLACES evaluation tracts. 1,074 plans pass the floor.

| Comparison | Intact | One lost | Two lost |
|---|---:|---:|---:|
| Intact | 83.66 | 28.74 | 15.59 |
| Two losses | 75.17 | 65.82 | 15.59 |
| Three radii | 81.19 | 72.06 | 25.63 |

### WV · 10 km

513 ACS design tracts and 546 PLACES evaluation tracts. 400 plans pass the floor.

| Comparison | Intact | One lost | Two lost |
|---|---:|---:|---:|
| Intact | 21.48 | 15.77 | 10.99 |
| Two losses | 21.48 | 15.77 | 10.99 |
| Three radii | 20.27 | 14.55 | 9.77 |
