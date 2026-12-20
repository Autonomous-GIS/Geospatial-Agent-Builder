## Highest modeled estimates

Using the supplied `places_nyc_tracts.csv`, I ranked tracts by `casthma_crudeprev`; the intervals are from `casthma_crude95ci`. Estimates are percentages. Borough labels map Kings to Brooklyn, New York County to Manhattan, and Richmond to Staten Island.

| Rank | Borough | Census tract GEOID | Estimate (%) | Reported 95% CI (%) |
|---:|---|---|---:|---:|
| 1 | Bronx | 36005031900 | **16.6** | 14.7–18.4 |
| 2 | Bronx | 36005014500 | 15.3 | 13.6–16.8 |
| 3 | Bronx | 36005005300 | 15.2 | 13.6–16.7 |
| 4 | Brooklyn | 36047090800 | 14.9 | 13.5–16.5 |
| 5 | Brooklyn | 36047094402 | 14.9 | 13.4–16.5 |
| 6 | Bronx | 36005037900 | 14.8 | 13.2–16.3 |
| 7 | Bronx | 36005005100 | 14.7 | 13.2–16.3 |
| 8 | Brooklyn | 36047098200 | 14.7 | 13.2–16.2 |
| 9 | Brooklyn | 36047103401 | 14.7 | 13.2–16.3 |
| 10 | Bronx | 36005002300 | 14.6 | 13.0–16.1 |
| 11 | Bronx | 36005036902 | 14.6 | 13.1–16.1 |
| 12 | Bronx | 36005043501 | 14.6 | 13.1–16.1 |
| 13 | Brooklyn | 36047089600 | 14.6 | 13.1–16.1 |
| 14 | Brooklyn | 36047090600 | 14.6 | 13.1–16.1 |
| 15 | Queens | 36081097202 | 14.6 | 13.4–15.8 |
| 16 | Brooklyn | 36047035701 | 14.5 | 13.0–16.1 |
| 17 | Bronx | 36005002701 | 14.4 | 12.9–15.9 |
| 18 | Bronx | 36005014701 | 14.4 | 12.9–15.9 |
| 19 | Bronx | 36005014702 | 14.4 | 12.9–15.9 |
| 20 | Brooklyn | 36047034300 | 14.4 | 13.0–16.0 |

## Geographic summary

The top 20 are concentrated in the **Bronx and Brooklyn**: 11 Bronx tracts and 8 Brooklyn tracts, plus 1 in Queens. None are in Manhattan or Staten Island. The top-20 cutoff is **14.4%**.

| Borough | Tracts in top 20 | Mean tract estimate (%)¹ | Borough maximum (%) and tract |
|---|---:|---:|---|
| Bronx | 11 | 12.1 | 16.6 — 36005031900 |
| Brooklyn | 8 | 10.6 | 14.9 — 36047090800 |
| Manhattan | 0 | 9.3 | 13.5 — 36061023200 |
| Queens | 1 | 9.1 | 14.6 — 36081097202 |
| Staten Island | 0 | 10.2 | 14.3 — 36085013301 |

¹Unweighted arithmetic mean of tract estimates, **not** a population-weighted borough prevalence rate.

These are point-estimate rankings, not evidence that nearby-ranked tracts differ statistically: the reported intervals overlap substantially. For the highest-estimate tract, the file reports 441 adults in the `totalpop18plus` field; this is population context, not an estimated asthma case count.

**Vintage limitation:** The supplied CSV has no release/model year or tract-boundary vintage fields. These results therefore describe the supplied table, but cannot be certified as the latest available estimates.

**Workspace outputs:** `nyc_asthma_tract_rankings.csv` (all supplied tracts), `nyc_asthma_top20.csv`, and `nyc_asthma_borough_summary.csv`.
