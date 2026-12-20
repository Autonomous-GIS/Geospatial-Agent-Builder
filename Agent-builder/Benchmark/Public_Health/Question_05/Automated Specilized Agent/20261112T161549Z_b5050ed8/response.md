## Tract-level association

I joined the supplied files by 11-digit tract FIPS and compared the asthma point estimates with each SVI rank, giving each tract equal weight. I treated SVI blanks and `-999` sentinels as missing, not as zero or low vulnerability. The outcome is the supplied modeled adult current-asthma prevalence estimate (`casthma_crudeprev`), on a percent scale; the `RPL_*` fields are relative ranks under the standard SVI convention, where higher values indicate greater relative vulnerability.

For the **2,221 tracts with both an asthma estimate and an overall SVI rank**, the association was moderately positive: **Pearson r = 0.47** and **Spearman ρ = 0.50**. The mean asthma estimate was **11.82%** in the highest overall-SVI quintile and **9.16%** in the lowest—a descriptive difference of **2.66 percentage points**. A simple unadjusted linear summary was about **0.33 percentage points higher prevalence per 0.1 increase in overall SVI rank**; this is not a causal effect.

The component ranks were also positively associated, but not equally so:

| SVI rank | Tracts with both values | Pearson r | Spearman ρ |
|---|---:|---:|---:|
| Overall | 2,221 | 0.47 | 0.50 |
| Theme 1 | 2,221 | 0.45 | 0.45 |
| Theme 2 | 2,221 | 0.44 | 0.45 |
| Theme 3 | 2,230 | 0.39 | 0.50 |
| Theme 4 | 2,221 | 0.17 | 0.19 |

Under standard SVI nomenclature, Themes 1–4 refer to socioeconomic status, household characteristics, racial/ethnic minority status and language, and housing type and transportation. **The supplied file does not include a data dictionary, so those labels should be checked against the source documentation.**

The citywide association varied by borough: correlations with overall SVI ranged from **0.05 in Queens** to **0.71 in New York County (Manhattan)**; the Bronx was **0.60**, Kings **0.41**, and Richmond **0.55**. A descriptive model accounting for borough differences remained positive, but weaker than the unadjusted association. This is a sensitivity check, not control for all confounding or spatial dependence. Weighting tracts by the supplied adult population also gave a positive association (**r ≈ 0.50**), but that answers a different question than treating each tract equally.

## Missingness and geographic comparability

The PLACES file contains **2,231 unique tracts**, and all 2,231 have an exact, unique FIPS match in the SVI file. The SVI file has **93 additional tract records** without a PLACES match; the supplied data do not explain that coverage difference. Among the matched tracts, the overall SVI rank and Themes 1, 2, and 4 are missing for **10 tracts each**; Theme 3 is missing for **one**. The asthma estimate is present for all matched tracts. Results use available paired values for each indicator.

The exact FIPS matches support comparing records for the shared tract IDs. They do **not**, by themselves, verify that both estimates use the same tract-boundary vintage or reference period. The supplied files do not document release years or boundary vintages and do not include tract polygons or a boundary crosswalk. Thus, this is a tract-ID-based comparison on shared records, not a verified same-vintage geographic overlay.

The asthma file also supplies tract-level 95% intervals; their median width is about **2.1 percentage points**. The correlations and quintile comparison use point estimates and do not propagate that interval uncertainty. I therefore do not treat them as precise tract rankings or report ordinary correlation-test p-values as decisive evidence.

## Interpretation

The results support a **descriptive ecological association**: among matched tracts with nonmissing SVI ranks, higher relative vulnerability generally coincides with higher modeled adult asthma prevalence. They do **not** establish that vulnerability caused asthma, that an individual in a higher-SVI tract has a particular risk, or that a specific exposure pathway explains the pattern. The analysis is area-level, lacks documented time alignment and causal adjustment, and does not account for spatial dependence. Diagnosis, access to care, reporting, population composition, and other contextual factors could contribute to the observed relationship. No local-cluster or spatial-spillover analysis was performed.

Saved artifacts: `nyc_asthma_svi_tract_join.csv` and `nyc_asthma_svi_analysis.json`.
