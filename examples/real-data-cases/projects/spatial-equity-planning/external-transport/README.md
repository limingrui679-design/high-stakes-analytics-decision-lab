# An external transport measure for the frozen five-site plans

[Explore all four plans by county](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/transport.html) · [CDC extraction and checksum](source.json) · [All 180 comparisons](../../../../../demo/transport.json) · [Original ACS closure study](../site-continuity/)

The four five-site choices and their Gazetteer coordinates are frozen from the ACS design. The separate CDC PLACES 2025 release supplies 1,597 Massachusetts tract locations, adult counts and model-based estimates of transportation hardship. The evaluation weights a tract by its adult population times that prevalence and tests every single-site closure. Fix the sites for all three radii and report state-wide and county-specific coverage using each area's own denominator. No CDC transport estimate enters site selection.

At 10 km the original composite plan reaches 43.79% of the statewide proxy with all sites open and 23.30% under its worst closure. The previously selected one-swap plan reaches 41.44% and 34.44%. The 11.14 percentage-point improvement in the worst case is smaller than the original composite-need result. The two studies measure different needs. The evaluation covers estimated access to frozen site locations, with no observed closure or travel behaviour. The CDC proxy and ACS demographic predictors can be correlated.

The pinned source request returns 1,597 distinct tract IDs, below the 10,000-row API limit. Verify the exact snapshot and rebuild from the repository root using `python examples/real-data-cases/projects/spatial-equity-planning/external-transport/replay.py --check`.
