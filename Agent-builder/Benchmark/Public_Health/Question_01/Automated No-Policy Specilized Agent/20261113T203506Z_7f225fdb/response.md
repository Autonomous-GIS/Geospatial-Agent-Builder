## Highest modeled current-asthma prevalence

The highest tract estimate in the supplied NYC file is **16.6%** in Bronx tract **36005031900**. Below are all **15 tracts estimated at 14.6% or higher**. Values and confidence intervals are percentages.

| Rank | Borough | Census tract GEOID | Estimate (95% CI) |
|---:|---|---|---:|
| 1 | Bronx | 36005031900 | 16.6 (14.7–18.4) |
| 2 | Bronx | 36005014500 | 15.3 (13.6–16.8) |
| 3 | Bronx | 36005005300 | 15.2 (13.6–16.7) |
| 4 | Brooklyn (Kings) | 36047090800 | 14.9 (13.5–16.5) |
| 4 | Brooklyn (Kings) | 36047094402 | 14.9 (13.4–16.5) |
| 6 | Bronx | 36005037900 | 14.8 (13.2–16.3) |
| 7 | Bronx | 36005005100 | 14.7 (13.2–16.3) |
| 7 | Brooklyn (Kings) | 36047098200 | 14.7 (13.2–16.2) |
| 7 | Brooklyn (Kings) | 36047103401 | 14.7 (13.2–16.3) |
| 10 | Bronx | 36005002300 | 14.6 (13.0–16.1) |
| 10 | Bronx | 36005036902 | 14.6 (13.1–16.1) |
| 10 | Bronx | 36005043501 | 14.6 (13.1–16.1) |
| 10 | Brooklyn (Kings) | 36047089600 | 14.6 (13.1–16.1) |
| 10 | Brooklyn (Kings) | 36047090600 | 14.6 (13.1–16.1) |
| 10 | Queens | 36081097202 | 14.6 (13.4–15.8) |

### Geographic pattern

The high end is concentrated in the **Bronx and Brooklyn**: together, those boroughs account for **210 of the 224 tracts in the citywide top decile** (defined by the ranked tract estimates; cutoff **12.6%**). The Bronx contributes 130 top-decile tracts and has the highest average tract estimate. Brooklyn contributes 80. The remaining top-decile tracts are in Queens (7), Staten Island/Richmond (4), and Manhattan/New York County (3).

For context, the **unweighted mean of tract estimates** is 12.10% in the Bronx, 10.60% in Brooklyn, 10.15% in Staten Island, 9.25% in Manhattan, and 9.13% in Queens. These are averages across tract estimates—not borough-wide, population-weighted prevalence estimates.

**Interpret cautiously:** tract rankings are descriptive, and the reported confidence intervals overlap; they do not establish that the highest-ranked tracts differ statistically from one another. This summary indicates a geographic concentration in the Bronx and Brooklyn, not a formally detected spatial cluster or cause.

**Data limitation:** I analyzed the supplied `places_nyc_tracts.csv` file. Its columns provide tract estimates and confidence intervals, but no source-release or estimate-reference year, model documentation, or tract-boundary vintage. I therefore cannot verify how recent the estimates are; “current asthma” refers to the measure, not a confirmed current-year estimate.

Files saved in Workspace: `nyc_highest_asthma_tracts_ge_14_6.csv`, `nyc_asthma_borough_summary.csv`, and `nyc_asthma_top10.csv`.
