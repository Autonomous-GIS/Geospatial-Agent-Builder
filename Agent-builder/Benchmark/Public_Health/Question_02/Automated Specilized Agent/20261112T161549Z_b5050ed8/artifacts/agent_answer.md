## Overall consistency

I compared the 2,231 supplied NYC census tracts using a **relative high-priority screen**: at or above the citywide 80th percentile for each indicator, with each tract weighted equally. This is an analytical comparison rule, not an official needs threshold.

The cutoffs were **11.8% for current asthma** and **14.6% for diabetes**. Because values tied at the cutoffs were included, this flagged 451 asthma tracts (20.2%) and 456 diabetes tracts (20.4%).

- **281 tracts were high on both indicators**: 62.3% of asthma-high tracts and 61.6% of diabetes-high tracts.
- **170 tracts were asthma-only** and **175 were diabetes-only**.
- The high-priority sets had a **44.9% Jaccard overlap**. The tract-level prevalence rankings were moderately associated (Spearman ρ = 0.50; Pearson r = 0.51).
- Although overall flag agreement was 84.5%, that is largely because 1,605 tracts were classified as neither. Overlap among the high-priority tracts is the more useful measure of consistency.

The result depends somewhat on the cutoff: at the top quartile, 63–64% of each indicator’s high set overlapped; at the top decile, about 54–55% overlapped. The indicators identify related priorities, but not interchangeable ones.

## Where the priorities differ

The table shows **both / asthma-only / diabetes-only** tract counts. Percentages are of all tracts in that borough. Boroughs were derived from the supplied county names.

| Borough | Both | Asthma only | Diabetes only |
|---|---:|---:|---:|
| **Bronx** | 174 (50.1%) | 47 (13.5%) | 26 (7.5%) |
| **Brooklyn** | 75 (9.7%) | 112 (14.4%) | 30 (3.9%) |
| **Queens** | 18 (2.6%) | 6 (0.9%) | 92 (13.5%) |
| **Manhattan** | 8 (2.6%) | 4 (1.3%) | 22 (7.2%) |
| **Staten Island** | 6 (5.0%) | 1 (0.8%) | 5 (4.2%) |

The **Bronx** has the clearest shared concentration: 174 tracts are high on both indicators. The main divergence is **asthma-only priority in Brooklyn** (112 tracts) versus **diabetes-only priority in Queens** (92 tracts). Manhattan also has more diabetes-only than asthma-only tracts. These are borough-level comparisons, not local cluster tests; the supplied location field is a point, not tract boundary geometry.

The supplied 95% intervals cross the chosen cutoff for 710 asthma estimates and 526 diabetes estimates. This is a useful caution that many classifications are near the selected boundary, but it is **not** a formal test of high-priority status: the cutoff itself is data-derived.

## Limits as measures of community health need

- “High” here means high **relative to other NYC tracts under the chosen rule**; it does not establish an absolute level of need or urgency.
- Prevalence is not case burden. A high percentage does not necessarily indicate the greatest number of affected residents; severity, control, and unmet care needs are not measured by this comparison.
- These are modeled, crude, tract-level indicators for two conditions—not a comprehensive measure of health need. Crude prevalence can reflect population composition as well as differences in disease.
- Tract-level estimates do not describe every resident, establish individual risk, or identify causes. Nor do these indicators measure service capacity, access, or actual use of care.
- The supplied files do not state the estimate year or full source and eligibility definitions, so the comparison cannot establish a trend or confirm the indicators’ temporal alignment.

For planning, these indicators should be considered alongside population counts, other health and social needs, service information, uncertainty, and community input—not used alone as an overall ranking of community need.

The tract-level flags and borough summary are available in Workspace as `nyc_tract_priority_flags.csv` and `nyc_tract_priority_by_borough.csv`.
