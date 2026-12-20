# Miami-Dade County tract median household income ranking — audit

## Result and estimand

`income_ranking.csv` orders Miami-Dade County census tracts from highest to lowest **reported** `median_household_income_usd_est` in `acs_fl.csv`. The input labels the measure in USD and as an estimate; it is interpreted as median household income (USD per household), not a count or a rate. The source population/universe, exact reference period, ACS table/product and vintage are **not documented in the supplied files**. The filename suggests ACS but does not establish the specific release or definitions. Thus, this is a ranking of the supplied point estimates, not a fully provenance-verified ACS release.

- Selected geography: state FIPS `12`, county FIPS `086`; 707 tract records.
- 690 tracts (97.6%) have finite, nonmissing income estimates and are ranked.
- 17 tracts have no reported income estimate; retained in the CSV with blank rank and an exclusion reason, not converted to zero.
- Direction: descending. Ties use competition ranks (`1, 1, 1, 1, 5`); equal values remain tied. GEOID sorts rows only for stable display inside a tie.
- Highest reported estimate: $250,001, tied across four tracts; next is $246,397 (rank 5). Lowest reported estimate: $7,969.

The top reported value is repeated four times at exactly $250,001. It may be a source ceiling/top-code, but no metadata was supplied to confirm that. Treat the four top tracts as tied on the input values; do not infer their true incomes are exactly equal or order them within that tie. No adjustment for inflation is possible because the period is unknown.

## Reliability assessment

**The numerical ordering is reproducible, but its substantive/reliability strength is limited.** This file contains point estimates only: there are no median-income margins of error (MOEs), standard errors, confidence intervals, or quality flags. Therefore uncertainty in tract medians, rank stability, or whether adjacent tracts differ cannot be quantified. The 1st–5th positions and all other rank gaps are descriptive orderings, not evidence of statistically meaningful differences. No significance test or uncertainty-aware rank bands are reported.

Income completeness is high but not complete: 17/707 estimates are missing (2.4%). The input also reports total population and poverty-universe counts, but neither is a household denominator for median household income; they were not substituted as denominators or used to manufacture a reliability measure. Nine tracts have reported total population zero; all nine have missing income, and the other eight missing-income tracts have positive reported total population. A positive population does not resolve a missing income estimate.

Geographic key checks passed: the tabular file has 707 unique GEOIDs for this county; the boundary layer has 707 unique county tract GEOIDs; the sets match exactly (707/707), with no unmatched tracts. This supports the attribute correspondence by GEOID but does not establish that the boundary vintage matches the estimate vintage—the boundary file has no vintage metadata either. No spatial allocation was performed.

Other limits: tract medians describe different household populations and can vary with tract composition and boundary/vintage changes. Small household samples can make tract estimates imprecise; here, the needed estimate-specific MOEs and household sample/universe metadata are absent. The reported ranking does not establish causation, policy priority, or practical importance.

## Method and validation

1. Read IDs as strings and selected `state == 12`, `county == 086` (Florida and Miami-Dade FIPS); kept the full GEOID as the join/check key.
2. Parsed the supplied income field as numeric. Ranked only its finite nonmissing values, descending, with minimum/competition tie ranks; kept missing rows unranked with an explicit reason. Used unrounded source values for ordering.
3. Checked unique GEOIDs and one-to-one tabular/boundary GEOID-set agreement. No rows were dropped for a geometry mismatch.
4. Re-read the output and independently recomputed descending ranks. Verified 707 output rows, 690 ranked values, descending order, ties, and missing handling.

The CSV retains the reported estimate, GEOID/name, available population and poverty context fields, rank, missingness reason, and explicit source-period/uncertainty caveats. Poverty variables are contextual only, not part of the ranking.

## Inputs and reproducibility caveats

- `acs_fl.csv`: tabular Florida tract estimates; exact table, source vintage, period and MOEs are not provided.
- `tracts_fl.gpkg`, layer `tracts`: Florida tract boundaries; no boundary-vintage metadata found.
- No remote lookup or external metadata supplementation was used.

For a defensible uncertainty assessment, provide the source table/product and period plus the exact tract-level median-income MOE (and any source quality/suppression metadata). Then ranks can remain descriptive while rank stability or appropriate pairwise comparisons are evaluated using source-specific guidance. Until then, interpret only the reported point-estimate order.
