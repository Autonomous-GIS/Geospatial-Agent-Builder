**They agree moderately, not consistently enough to use either indicator as a stand-in for the other.** I defined “high priority” as a tract at or above the NYC-wide 90th percentile for that indicator, including ties. This is a relative comparison threshold, not a policy-defined measure of need. The cutoffs are 12.6% for modeled current-asthma prevalence and 16.3% for modeled diabetes prevalence.

Of 2,231 tracts, **124 are high on both indicators**—about 54% of the asthma-high set and 55% of the diabetes-high set. Another 107 are asthma-only and 100 diabetes-only. The tract-level Spearman rank correlation is about 0.50. At a less restrictive 80th-percentile cutoff, 281 tracts are high on both, about 62% of each indicator’s priority set; the overlap therefore increases with the chosen threshold.

| Borough | High on both | Asthma-only high | Diabetes-only high |
|---|---:|---:|---:|
| Bronx | 84 | 46 | 30 |
| Brooklyn (Kings) | 29 | 58 | 17 |
| Manhattan (New York) | 2 | 1 | 12 |
| Queens | 6 | 1 | 38 |
| Staten Island (Richmond) | 3 | 1 | 3 |

The main shared concentration is in the **Bronx**. Asthma-only priorities are concentrated in **Brooklyn and the Bronx**; diabetes-only priorities are more numerous in **Queens**, with additional tracts in the Bronx and Manhattan. The supplied-location plot also shows clusters of shared and asthma-only points in the Bronx and Brooklyn, while diabetes-only points are more prominent across Queens and in parts of Manhattan. It plots tract locations, not tract or borough boundaries, so it supports broad geographic comparison—not claims about specific neighborhoods.

**Treat the cutoff-based classifications as approximate.** The companion file supplies 95% intervals, and many point-estimate priorities are near the chosen threshold: 196 of 231 asthma-high tracts and 125 of 224 diabetes-high tracts have intervals that cross their respective cutoff. That does not provide a probability that a tract is or is not a priority, but it cautions against treating the ranked lists as definitive.

Neither indicator is an overall measure of community health need. Each represents one modeled, crude prevalence outcome; neither captures the full range of health conditions, disease severity or control, access to care, unmet need, environmental risks, or available resources. Crude prevalence can reflect differences in population composition, and area-level estimates do not describe every resident. The rankings are relative to other NYC tracts, not absolute measures of need or expected case counts. The supplied files do not identify the model version or reference year, so those should be verified before using the comparison for decisions. One diabetes estimate also merits a data check: Queens tract 36081042600 is listed at 44.7% (95% interval 41.9–47.5); the companion file’s total-population field is 364. That is a reason to review the estimate and tract context, not proof of an error.

The plotted point map and analysis record are saved as `Workspace/nyc_asthma_diabetes_priority_points.png` and `Workspace/skill_task_state.json`.
