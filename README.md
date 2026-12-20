# High-Stakes Analytics & Decision Lab

Turn a decision about people or resources into a reproducible comparison. The lab includes 30 public-data cases, a reusable analysis skill and an [interactive case explorer](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/).

[![Weighted need coverage for four five-site plans with all sites open and after the worst single closure](examples/real-data-cases/projects/spatial-equity-planning/site-continuity/continuity.svg)](examples/real-data-cases/projects/spatial-equity-planning/site-continuity/)

## Can five service sites withstand a closure?

Five nominal sites can depend heavily on one location. At a 10 km radius, closing the most consequential site in the Massachusetts composite-need plan drops coverage from **79.3% to 26.4%**. A single replacement chosen from 476 portfolios retains **78.5%** with all sites open and **69.1%** under the worst single closure. These are modeled shares of weighted need across 1,495 complete-case tracts. [Inspect the swap and all 60 closure outcomes](examples/real-data-cases/projects/spatial-equity-planning/site-continuity/)

**[Compare two-site closures ↗](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/stress.html)** · 15,504 plans · 20 candidates · 5 sites

After the worst pair of closures, a plan protecting 95% of the best intact ACS score covers 28.61% of weighted transport need at 10 km. The one-swap plan covers 16.78%. [Methods and results](examples/real-data-cases/projects/spatial-equity-planning/closure-frontier/README.md)

**[Compare eight regions ↗](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/transfer.html)** · 8 jurisdictions · 4,336 PLACES tracts · 15,504 plans each

At 10 km, closing two sites in each of eight jurisdictions leaves the intact plan covering 24.77% of regional need and the two-loss plan covering 28.70%. Three jurisdictions gain and five tie. [Methods and results](transfer/README.md)

[**Where should two backups go?**](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/transfer.html#backup) For the two-loss plan at 10 km, protecting shared catchments raises average worst-case coverage from 45.51% to 49.31%. Choosing the two largest single losses leaves it unchanged. [See the ACS selection and PLACES test](transfer/BACKUP.md).

[**What if only two sites close across all 40?**](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/transfer.html#shared) With equal weight per region, the three-radius plan leads at 45.65%, just ahead of the two-loss plan at 45.51%. Pool all modeled need and the intact plan leads at 39.76%. [Compare all 821 closure sets per plan](transfer/SHARED.md).

## Explore the evidence

[Evaluate all four frozen plans using CDC transportation hardship →](https://limingrui679-design.github.io/high-stakes-analytics-decision-lab/demo/transport.html) · [Source and study](examples/real-data-cases/projects/spatial-equity-planning/external-transport/)


| Goal | Entry point |
|---|---|
| Compare 30 published cases and their inputs | [Case catalogue](examples/real-data-cases/README.md) · [Project guide](PROJECT_GUIDE.md) |
| Install the skill or start a local analysis | [Getting started](docs/getting-started.md) |
| Inspect the reports, code and checks | [Architecture](docs/architecture.md) · [Repository layout](docs/repository-layout.md) · [Verification](docs/verification.md) |
| Use a stable release | [v1.1.2](https://github.com/limingrui679-design/high-stakes-analytics-decision-lab/releases/tag/v1.1.2) · [Documentation](docs/README.md) |

```sh
npx skills add limingrui679-design/high-stakes-analytics-decision-lab -g
```

<details>
<summary>Portfolio counts and validation</summary>

The public portfolio contains 30 primary reports and 16 conditional briefs—46 intelligence products in total—plus 176 canonical accessible figures: 95 evidence figures and 81 decision figures.

The 120 public tests cover numerical behavior, evidence lineage and reproducibility. Run the complete 120-test suite, the 30-case rebuild and seven network checks with `make verify`. Run `node --test transfer/shared.test.cjs` for the interactive comparisons.

</details>
