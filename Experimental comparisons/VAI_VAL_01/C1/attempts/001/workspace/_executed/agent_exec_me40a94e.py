import os
W=os.environ['AGENT_WORKSPACE']
text=r'''# Florida PM$_{2.5}$ and poverty: evidence coverage and inference assessment

## Bottom line

The inputs support a **limited, descriptive county-level comparison**, not a robust statewide test of whether poverty is associated with worse air quality. The socioeconomic estimates cover every Florida county and allow an internally consistent county poverty rate to be calculated. PM$_{2.5}$ monitoring is geographically sparse: 16 of 67 counties have records in 2023, 18 in 2024, and only 15 have at least 274 observed calendar days in 2023 (the stated 75%-of-days screening rule). The monitored counties are not a representative statewide sample, and monitor coverage is not uniform within counties.

For those 15 counties, the 2023 county poverty rate and annual, site-balanced monitor mean have a weak positive descriptive association (Pearson *r* = 0.187; Spearman *ρ* = 0.311). This does **not** establish a meaningful general relationship: most counties are unmonitored, the comparison is ecological, monitoring locations do not represent all residents, and the ACS estimate vintage is not specified in the input. The appropriate conclusion is that these files permit a small matched-county exploratory comparison, but **do not support a statewide or causal inference about poverty and PM$_{2.5}$**.

## Data coverage and comparability

- **Socioeconomic estimates (`acs_fl.csv`):** 5,160 unique Florida tract GEOIDs, with records in all 67 counties; no missing poverty-universe or below-poverty estimates and no below-poverty estimate exceeding its universe. For each county, I summed tract `below_poverty_est` and `poverty_universe_est`, then computed `100 × summed below-poverty / summed poverty-universe`. This is preferable to averaging tract rates, and uses the poverty universe rather than total population as the denominator. The file does not expose a reference year/vintage, margins of error, or other uncertainty fields, so temporal alignment with the air data and uncertainty in county rates cannot be evaluated here.
- **Air records (`pm25_daily.csv`):** 55,220 Florida records dated 2023-01-01 through 2024-12-31, all labeled `Micrograms/cubic meter (LC)`. Records occur in 16 counties in 2023 and 18 in 2024; 49 of 67 counties have no record in either year. Sampling-duration labels are mixed (`1 HOUR`, `24-HR BLK AVG`, `24 HOUR`), and some dates have multiple records/POCs. These are monitor observations, not a continuous surface or population-weighted exposure estimate.
- **County geography:** all 67 Florida county polygons are present in `counties.geojson`, and tract/counties join completely using state/county GEOIDs. PM is assigned to county using its reported state and county FIPS, not by geocoding or spatially reallocating observations.
- **Spatial QA issue:** a 2024 site (site number 2002; reported county FIPS 097, 80 records) has coordinates inside the supplied Orange County polygon (FIPS 095). It remains assigned to FIPS 097 in the CSV to avoid silently changing source attribution. This is a reason to verify source station metadata before using 2024 county comparisons. It does not affect the 2023 comparison described below.

## Comparison performed

To avoid treating counties without adequate annual coverage as comparable, I use **2023 only** and flag counties with PM on at least 274 distinct days (75% of 365 days) as comparison-eligible. This is a pragmatic screening threshold for this descriptive analysis, not a regulatory completeness criterion. Fifteen counties qualify; one additional county has some 2023 records but only 228 observed days. Eligibility does not guarantee that the observed dates are seasonally balanced.

For each monitor site and date, I averaged the provided daily means across records/POCs, then calculated each site's mean over its observed 2023 site-days. The county PM value is the unweighted average of those site means, so a county with more records or more continuously reporting instruments does not automatically dominate the result. County poverty rates were derived by summing the tract poverty numerator and denominator before division. The comparison is a matched-county descriptive correlation, with one county as one observation (n = 15); no significance testing or causal model is claimed.

| 2023 comparison, 15 counties | Result |
|---|---:|
| Observed PM days per county | 311–365 of 365 |
| County PM site-balanced annual mean | 6.80–9.91 µg/m³ |
| County poverty rate | 8.59%–21.17% |
| Pearson correlation (PM mean vs. poverty rate) | *r* = 0.187 |
| Spearman rank correlation | *ρ* = 0.311 |

The simple pattern is not a consistent poverty gradient. For example, among these counties, Escambia has the highest site-balanced PM mean (9.91 µg/m³; poverty 14.71%), while Alachua has the highest poverty rate (21.17%) but a PM mean of 7.03 µg/m³. These are county averages, not residents' exposures.

As sensitivity checks, using the raw-record-weighted county PM mean instead of equal-weighting sites gives Pearson *r* = 0.210 and Spearman *ρ* = 0.421. Including the extra, less-covered county (all 16 counties with any 2023 records) changes the site-balanced correlations to *r* = 0.283 and *ρ* = 0.388. These changes underline sensitivity to construction and selection; neither comparison cures statewide coverage gaps or supports population-level inference.

## What can and cannot be concluded

**Supported:** county poverty estimates can be constructed for the full state; monitor-based county PM summaries can be calculated for a subset; and a limited exploratory comparison can be reproduced from the supplied files. The 2023 subset does not show a strong linear county-level association.

**Not supported:** ranking all Florida counties by air quality; concluding that poorer Floridians experience higher or lower PM$_{2.5}$ exposure; comparing individual or neighborhood conditions; attributing differences to poverty; or making a causal or health-risk claim. Ambient monitors sample specific locations and may not represent county-wide conditions or where people live. County aggregation also hides within-county variation (ecological fallacy). Sparse and non-random monitor placement, incomplete temporal coverage, mixed monitoring schedules, and possible station-county attribution issues add uncertainty. No population, housing, or other spatial weighting was available to estimate exposure, and the input files lack enough provenance to verify estimate vintage, monitoring-selection design, or uncertainty margins.

A stronger study would verify data vintages and station metadata, establish time-matched and sufficiently complete monitor summaries (or a validated spatial PM surface), quantify uncertainty, and use population/tract-level exposure estimation with explicit spatial and temporal assumptions. Any resulting association would still need a defensible design before causal interpretation.

## Deliverable

`fl_evidence_coverage.csv` contains one row for each Florida county. It includes county name/FIPS, the tract count and aggregated poverty estimates/rate, annual PM coverage and summary fields for 2023 and 2024, a 2023 comparison-eligibility flag, and a point-in-county mismatch-site count. Blank PM values mean **no county records for that year**, not zero PM. Coverage percentages are distinct calendar days with at least one record divided by 365 (2023) or 366 (2024). PM means are in µg/m³. `pmYYYY_record_weighted_mean_ug_m3` is included as a sensitivity metric; the primary comparison uses `pmYYYY_site_balanced_mean_ug_m3`.

The delivered statistics are reproducible from the supplied input files; source vintages, margins of error, and monitor metadata not present in those files were not inferred.
'''
path=os.path.join(W,'inference_assessment.md')
open(path,'w').write(text)
print(path,os.path.getsize(path),os.path.getsize(os.path.join(W,'fl_evidence_coverage.csv')))