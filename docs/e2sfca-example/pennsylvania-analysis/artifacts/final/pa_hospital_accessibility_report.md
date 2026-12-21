# Pennsylvania hospital accessibility: E2SFCA results

**Deliverables:** [static map](pa_hospital_accessibility.png) · [tract CSV](pa_tract_e2sfca_scores.csv) · [tract GeoJSON](pa_tract_e2sfca_scores.geojson) · [site inventory](pa_hospital_sites.csv) · [county summary](pa_county_accessibility_summary.csv) · [sensitivity table](pa_e2sfca_sensitivity.csv) · [model metadata](pa_e2sfca_model_metadata.json)

## What was modeled

This is an **area-level estimate of potential spatial accessibility**, not observed hospital use. The base score for each Pennsylvania census tract is an enhanced two-step floating catchment area (E2SFCA) measure:

\[R_j = S_j / \sum_i(P_i w_{ij}), \qquad A_i = \sum_j(R_j w_{ij})\]

where each unique hospital location has **Sⱼ = 1 site-equivalent**, each tract contributes its 2023 ACS total population **Pᵢ** (with 2020 Decennial fallback for 15 absent NY tract IDs), and the same distance-decay weight is applied in both steps. The reported score is **1,000 × Aᵢ**, in *listed hospital-site equivalents per 1,000 residents*. It is neither a probability nor a count of visits.

The base impedance is great-circle **straight-line distance**, calculated with the haversine formula on longitude/latitude (spherical Earth radius 3,958.7613 miles). Weights are **1.0 at ≤15 miles, 0.5 at >15–30 miles, 0.1 at >30–60 miles, and 0 beyond 60 miles**. A pair exactly at 60 miles is included at 0.1. There is no road-network or travel-time model.

Demand is total population (not need-adjusted) in 2023 census tracts. The population values are 2023 ACS 5-year estimates, except for 15 NY tract IDs missing from the 2023 ACS response; those use 2020 Decennial Census P1 counts. Each tract is represented by one interior point, not a population-weighted location. Pennsylvania scores use the complete population dataset joined to 2023 TIGER tract geometry across Pennsylvania and nearby states (2023 ACS 5-year estimates except the 15 explicit NY decennial fallbacks): **NY, NJ, DE, MD, WV, OH, VA, DC, CT, MA, MI, and VT**. This covers states within 120 miles of the Pennsylvania state polygon so that demand can compete for providers located up to 60 miles beyond a Pennsylvania origin. Providers are PA DOH sites plus open RAPT sites in nearby states that reach at least one PA tract origin within 60 miles. Cross-boundary facilities are therefore represented rather than treating the state line as a service barrier.

## Results

The model covers **3,446 Pennsylvania tracts** and **12,986,518 residents**. Its population-weighted statewide mean is **0.0185 site-equivalents per 1,000 residents**; the population-weighted median is **0.0190** (10th–90th population-weighted range **0.0121–0.0257**). Individual tract scores range **0.0075–0.0399**. Across the map, darker classes indicate higher modeled potential accessibility. Map classes are quantiles among positive-scoring tracts, not policy or clinical thresholds.

**0 tracts (0 people; 0.00% of the state population)** have zero modeled score because no included hospital site is within the 60-mile cutoff of the tract point. This is a model/data result, not proof that residents cannot obtain hospital care: it can reflect source coverage, the point approximation, or access beyond the cutoff.

The PA layer supplied 226 point records, which collapse to **223 unique coordinate locations** under the one-site-per-location supply proxy. The external HIFLD/RAPT inventory contributed **495 unique open sites** with at least one PA tract origin within 60 miles. The resulting supply inventory has **718 site-equivalents**. Exact co-located points within a source are combined conservatively; distinct names at the same coordinate are retained in the site inventory but count as one location-equivalent.

### County contrasts

These are **population-weighted averages of tract scores**, not county-level E2SFCA calculations. They can conceal substantial within-county differences.

Lowest five counties by population-weighted tract score:

| County | Population | Weighted mean score | Population share in zero-score tracts |
|---|---:|---:|---:|
| Pike | 59,691 | 0.0104 | 0.0% |
| Monroe | 167,784 | 0.0107 | 0.0% |
| Adams | 105,183 | 0.0108 | 0.0% |
| Northampton | 315,927 | 0.0112 | 0.0% |
| Lehigh | 375,408 | 0.0124 | 0.0% |

Highest five counties:

| County | Population | Weighted mean score | Population share in zero-score tracts |
|---|---:|---:|---:|
| Warren | 38,174 | 0.0338 | 0.0% |
| McKean | 40,149 | 0.0313 | 0.0% |
| Erie | 269,544 | 0.0277 | 0.0% |
| Potter | 16,276 | 0.0269 | 0.0% |
| Blair | 121,854 | 0.0268 | 0.0% |

The lowest county means are concentrated in the northeast/eastern corridor (Pike, Monroe, Adams, Northampton, and Lehigh); the highest include northern/rural counties (Warren, McKean, Erie, Potter, and Blair). This reflects relative listed-site supply against modeled competition and the chosen distance weights—not shorter travel times or guaranteed hospital capacity. No PA tract has zero modeled access under the 60-mile specification, although the relative score varies substantially.

### Sensitivity to catchment/decay assumptions

The selected decay and cutoff are transparent scenario parameters, not empirically estimated behavior. The table shows two alternatives: a 30-mile stepped-decay catchment (1.0/0.5) and a 60-mile uniform-weight catchment (the traditional hard-cutoff 2SFCA variant). Rank correlation is across Pennsylvania tracts; top-decile overlap compares each alternative’s highest-scoring 10% of tracts with the base specification.

| Scenario | Population-weighted mean | Population-weighted median | Population with zero score | Spearman rank vs. base | Top-decile tract overlap |
|---|---:|---:|---:|---:|---:|
| Base: 60mi stepped decay | 0.0185 | 0.0190 | 0.0% | 1.000 | 100.0% |
| 30mi stepped decay | 0.0184 | 0.0183 | 0.0% | 0.920 | 51.6% |
| 60mi uniform weight | 0.0179 | 0.0164 | 0.0% | 0.623 | 34.8% |

The 30-mile scenario retains a Spearman rank correlation of 0.92 but overlaps only 52% of the base top decile; the uniform 60-mile scenario has rank correlation 0.62 and top-decile overlap 35%. Thus, average score levels change modestly, but hotspot rankings are sensitive to the decay specification. This comparison is not empirical validation of realized access or travel behavior.

## Data, lineage, and validation

- **Pennsylvania hospital sites:** [PA Department of Health / PASDA, DOH Hospitals 2025-11 GeoJSON](https://www.pasda.psu.edu/json/DOH_Hospitals202511.geojson), with [REST layer metadata](https://mapservices.pasda.psu.edu/server/rest/services/pasda/DepHealth/MapServer/6?f=pjson). The downloaded GeoJSON and live REST count each return **226 features**, all with `CERTAINTY=00` (rooftop per the metadata). The layer description still claims **247** hospitals and includes an old 2016 update note; this mismatch is unresolved, so calculations use the 226 actual returned features, not 247.
- **Out-of-state hospital sites:** [HIFLD/RAPT Hospitals layer 6](https://services.arcgis.com/XG15cJAlne2vxtgt/ArcGIS/rest/services/Hospitals_RAPT/FeatureServer/6?f=pjson). The service returned 8,514 nationwide features in five paged queries. The nearby-state subset was filtered to `STATUS=OPEN`; source record dates for included locations span **2024-01-09 to 2025-04-08** and sources/types are heterogeneous.
- **Population:** [2023 ACS 5-year API](https://api.census.gov/data/2023/acs/acs5?get=NAME,B01003_001E&for=tract:*&in=state:42&in=county:*), table **B01003_001E** (total population), by tract for the 13 search states. The 2023 ACS response did not return 15 New York tract GEOIDs present in TIGER; for those only, 2020 Census [Decennial PL table P1_001N](https://api.census.gov/data/2020/dec/pl?get=NAME,P1_001N&for=tract:*&in=state:36&in=county:*) supplied explicit fallback counts. The 2020 fallbacks total 80,760 residents across 15 tracts; their GEOIDs are listed in the model metadata JSON. The Pennsylvania tract CSV/GeoJSON include a `population_source` field (all Pennsylvania output tracts use 2023 ACS).
- **Boundaries:** [2023 TIGER/Line tract files](https://www2.census.gov/geo/tiger/TIGER2023/TRACT/). Tract GEOID joins to the population source are one-to-one and complete; all loaded tract polygons were non-empty and valid. Representative points were created from tract polygons in a manually parameterized GRS80/CONUS Albers projection. The GeoJSON is delivered as longitude/latitude for EPSG:4326 consumers; TIGER NAD83 coordinates were passed through without a grid-based datum shift (a negligible distinction at this map scale).

Validation checks: all provider and demand records have stable unique IDs after documented location grouping; Population and TIGER tract keys joined one-to-one after documented 2020 fallback; PA population totals were retained through the join; all modelled providers have positive weighted demand denominators; all accessibility scores are finite and nonnegative; distance cutoffs/weights were checked at 0, 15, 30, and 60 miles; duplicate PA feature coordinates and external-site coordinates were collapsed to a location-level proxy; and a provider denominator plus a PA-origin score were independently recomputed from all candidate origins/providers. The hand-checkable two-origin/two-provider formula test returned **9.0 and 10.5 site-equivalents per 1,000** as expected. The accessibility scores are not expected to sum to supply.

## Limitations and interpretation

1. **Capacity proxy:** one coordinate location equals one site-equivalent. Beds, staffed capacity, service volume, specialty, and facility size are unavailable for PA records, so site count is not interchangeable with capacity. Co-located institutions may be undercounted after location collapsing; conversely, missing sites can inflate scores.
2. **Eligibility and operational status:** the PA layer provides no hospital type/status field, so all PA-listed locations are treated as eligible. Nearby out-of-state records are restricted to RAPT `OPEN`, but include multiple categories (general acute, critical access, psychiatric, rehabilitation, long-term care, military, and others). The statewide provider inventories are not perfectly harmonized.
3. **Travel and within-tract variation:** straight-line distance ignores roads, terrain, traffic, transit, mode availability, and direction restrictions. One tract point does not represent where residents live; within-tract variation and the modifiable areal unit problem remain.
4. **Demand and service:** total population is not clinical need, and the model omits insurance, affordability, referral patterns, quality, appointment/service availability, and preferences. It estimates potential geographic access, not actual utilization or individual access.
5. **Source boundaries and time:** outside-state providers come from a multi-source inventory with dates spanning 2024-01-09 to 2025-04-08; the PA source has a stale metadata/feature-count discrepancy. The 15 neighboring NY tracts using 2020 population fallbacks introduce a date mismatch and may affect competition denominators in the northeast. Despite the wider search geography, omitted provider/population records can still affect edge denominators and scores. Model parameters are scenario choices, not empirically calibrated thresholds.

**Interpretation:** read a high score as more modeled site-equivalent supply relative to competing population under the stated distance-decay assumptions—not as a guarantee of timely, affordable, high-quality hospital care. A zero means no included site was reachable under this model’s 60-mile point-to-point cutoff, not necessarily no real-world access.
