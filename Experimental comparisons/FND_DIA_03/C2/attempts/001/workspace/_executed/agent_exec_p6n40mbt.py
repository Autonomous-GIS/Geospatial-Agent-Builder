from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Miami-Dade median household income: recovery assessment

## Determination

A defensible Miami-Dade County **median household income cannot be recovered from the supplied tract-level estimates**. The file contains tract medians, not the household-level income distribution (or sufficient distributional components) needed to calculate a county median. Medians are non-additive: neither summing, averaging, weighting, nor taking a median of tract medians produces the pooled county household median in general. This remains true even if every tract median were present.

The CSV therefore leaves the direct county-median value blank and labels summary calculations as descriptive or proxy results, not as a county median estimate.

## What was inspected and computed

- `acs_fl.csv` has 5,160 Florida tract rows and fields for total population, tract median household income, poverty universe, below-poverty count, and geographic identifiers. It does **not** identify a reference year/vintage, source table or estimate method, household counts, margins of error, survey design, or the reason for missing values.
- Miami-Dade was selected by state FIPS `12` and county FIPS `086`. The file contains **707 unique tract GEOIDs**; **690** have a nonmissing tract median household income estimate and **17** are missing (97.59% tract-count coverage). The nulls were not treated as zero. Their suppression/status meaning is unknown.
- The 707 Miami-Dade GEOIDs match the 707 Miami-Dade tract records in `tracts_fl.gpkg`; the matched geometries are unique, valid, and nonempty. The geometry file was only used as a geographic ID check; no spatial interpolation is needed because aggregation is within the same named county.
- Available-income tract medians range from **$7,969 to $250,001**. The arithmetic summaries in `aggregation_comparison.csv` use the 690 nonmissing values.

## County-level alternatives in the comparison file

- **Median of tract medians: $73,093.** This is the median across tract-level estimates, with tracts—not households—as the observations. It is not a county household median.
- **Unweighted mean of tract medians: $81,040.52.** This gives every reporting tract equal influence and is not a county median or a pooled household income statistic.
- **Population-weighted mean of tract medians: $80,041.32.** This is a diagnostic proxy only. Total population is not a household count, and a weighted average of local medians does not recover the county median. It covers 2,709,320 of 2,738,356 supplied population-estimate units (98.94%) among tracts with a reported median.
- **Poverty-universe-weighted mean of tract medians: $80,168.00.** Also only a proxy; people in the poverty universe are not households and are not a suitable household-income weight. It covers 2,681,426 of 2,698,120 supplied poverty-universe units (99.38%) among tracts with a reported median.
- The supplied additive poverty components can support a different county-level descriptive measure, conditionally: **397,279 / 2,698,120 = 14.7243%** below poverty. This pools numerators and denominators rather than averaging tract percentages. It is not an income statistic. Its interpretation as a county poverty proportion assumes compatible definitions, period, and coverage across tracts, which the input files do not document. The summed total population estimate is **2,738,356 persons**, subject to the same lack of vintage/source metadata.

These values are estimates or summaries of estimates, not independently observed exact counts. No survey uncertainty can be calculated from the supplied fields; no margins of error are present.

## Recommended recovery path

Obtain the **published county-level median household income estimate for Miami-Dade for the same reference period and definition**, ideally with its margin of error and source/table metadata. If that estimate is unavailable, household-level income data or a valid distributional tabulation with the applicable survey weights and design information would be needed to estimate the county median. Do not infer it from tract medians, even by weighting those medians.

Before comparing or publishing any result, establish the intended vintage/universe and clarify the 17 missing tract values (for example, suppressed, not applicable, or unavailable). If the county poverty proportion is used, verify component compatibility and apply the source's uncertainty method.

## Artifacts

- `aggregation_comparison.csv` — county-level candidates, computed values where supportable, coverage, methods, and limitations.
- `skill_task_state.json` — concise input, method, evidence, validation, and unresolved-assumption record.
'''
(w/'recovery_note.md').write_text(note)
import pandas as pd
x=pd.read_csv(w/'aggregation_comparison.csv')
print('csv records',len(x),'columns',x.columns.tolist())
print('note bytes',(w/'recovery_note.md').stat().st_size)
print('preview rows')
print(x[['alternative','value','coverage']].to_string(index=False))