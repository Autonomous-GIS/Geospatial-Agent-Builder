# Miami-Dade County tract median household income ranking — audit

## Deliverables and scope

`income_ranking.csv` contains all **707** Miami-Dade County census-tract records present in the supplied estimate file. The county was selected using Florida state FIPS `12` and Miami-Dade county FIPS `086` (11-digit tract GEOIDs begin `12086`). The ranked indicator is `median_household_income_usd_est`, interpreted as the supplied estimated median household income in USD. This is a ranking of point estimates, not a ranking of household counts, income shares, or statistically distinguishable “true” tract incomes.

The CSV columns are `rank`, `GEOID`, `tract_name`, and `income_estimate_usd`. GEOIDs are kept as strings (including leading zeros where applicable). Records without a usable estimate are retained at the bottom with blank rank and estimate; they are not treated as zero.

## Ranking method

- Convert the supplied income estimate to numeric; rank available values **highest to lowest** using the unrounded source values.
- Use **competition ranks** (`method=min`): tied estimates share the best rank and following ranks are skipped. A secondary GEOID sort only makes tied rows display deterministically; it does not break their substantive tie.
- Preserve missing estimates as unranked. Dollar values are emitted as whole-dollar integers because every usable value in the input is integer-valued.

## Results and data checks

- **707** county rows and **707** unique tract GEOIDs in the estimate file; **690** usable income estimates and **17** missing estimates (2.4%).
- The estimates contain **677** distinct values. There are **11 tied-value groups** (13 repeated records beyond the first in each group); ties are shared ranks.
- Highest supplied value: **$250,001**, reported for four tracts; all receive rank 1. Next value is **$246,397** (rank 5). The repeated $250,001 value is a potential upper-limit/top-code signal, but the supplied files do not include documentation to establish its meaning. Do not interpret the four tied tracts as equal in underlying income, or assume $250,001 is an uncensored exact median.
- Lowest nonmissing supplied value: **$7,969**. Median of the 690 available point estimates: **$73,093**.
- Cross-check against `tracts_fl.gpkg`: 707 Miami-Dade tract polygons, 707 unique GEOIDs, and exact one-to-one ID coverage with the estimate records (no unmatched IDs in either direction). Geometry was used only for this coverage check; no spatial join or geometric calculation was needed for ranking.
- Numeric inspection found no negative or nonnumeric income values among the 690 nonmissing entries. Missing values remain missing.

## Reliability assessment

**The computed order is reproducible as a ranking of the supplied point estimates, but its statistical reliability is indeterminate from these inputs.** The CSV provides no margin of error, standard error, confidence interval, source citation, estimate year/period, ACS product/table identifier, or explanatory metadata. Thus the ranking cannot be assigned confidence intervals, tested for statistically meaningful differences, or evaluated for period/geographic comparability from the files alone. Adjacent ranks—especially where dollar differences are small—should not be read as meaningful differences. The point-estimate order is descriptive, not evidence that one tract's underlying median is definitively greater than another's.

The four identical top values deserve particular caution because they may be capped or otherwise specially encoded; absent source documentation, even the distinction between their estimated values and uncensored medians is unknown. More generally, income estimates may have substantial sampling uncertainty, but no MOEs are available to quantify it. A reliable uncertainty-aware comparison requires the originating release's metadata and tract-level MOEs (or other prescribed uncertainty measures); for pairwise or rank-probability analysis, use the source's guidance and account for dependencies where appropriate. Do not infer significance from rank differences alone.

## Limitations / assumptions

1. The estimate field name and units indicate USD, but the source, reference period, dollar-year basis, universe, and release were not documented in the supplied CSV. They are therefore not asserted here.
2. The estimates are assumed comparable across the rows because they are delivered in one field/file; the inputs do not independently prove common vintage/definition.
3. The geography check establishes matching IDs only, not boundary vintage or estimate-boundary compatibility.
4. Missing estimates (17 tracts) have no rank. No imputation was made.
5. The ranking uses raw point estimates and does not account for sampling error or potential top-coding.

## Reproduction

Filter `acs_fl.csv` to `state == '12'` and `county == '086'`; parse `median_household_income_usd_est` as numeric; apply descending competition rank with missing values unranked; sort ascending by rank and then GEOID (missing ranks last). Validate tract coverage by comparing GEOIDs to the Miami-Dade subset of `tracts_fl.gpkg`.
