import os
out=os.environ['AGENT_WORKSPACE']
note='''# Denominator note — Centre County poverty estimates

## Recommendation

For a report describing the **share of people in poverty**, use `poverty_universe_est` as the denominator, and report `poverty_universe_rate_pct` from `centre_poverty_estimates.csv`. The county estimate is **16.32%** (22,319 estimated people below poverty / 136,787 estimated people in the poverty universe). This is the relevant denominator because the poverty estimate is defined for the population whose poverty status is determined, not the entire resident population.

The alternative `total_pop_denominator_rate_pct` divides by total population and gives **14.07%** (22,319 / 158,576). It is a different measure: it uses people outside the poverty universe in its denominator and therefore understates the poverty share among the poverty universe by about **2.24 percentage points** here. Do not label the total-population ratio as the poverty rate.

## Aggregation and contents

The CSV contains one record for each of the 41 Centre County census tracts and a county aggregate row. County counts were summed first, then each rate was calculated from its respective summed denominator. Tract rates were calculated from that tract's counts. Rates are percentages; they are not averages of tract rates. The supplied tract table matched the Centre County geography records by GEOID (41 of 41). Estimates are retained as supplied; rates are rounded to six decimal places in the file.

## Important data-quality qualification

Census Tract **112.02** has `total_population_est` = 3,879 but both `poverty_universe_est` and `below_poverty_est` = 0. Its poverty-universe rate is left blank (undefined), not treated as 0%. Confirm whether these zero values are genuine or represent unavailable/missing data before publishing tract results. If they are missing-coded zeros, the county totals and 16.32% rate will also need correction. The county figure above is therefore a calculation from the supplied estimates, conditional on their validity.

The input does not identify the estimate reference period or provide margins of error/uncertainty. Verify the period, definitions, and uncertainty metadata before publication; avoid implying more precision than the estimates support. The selected ratio is a descriptive poverty measure, not an individual-level or health-outcome risk estimate.

## Field definitions

- `total_population_est`: supplied total-population estimate; alternate denominator only.
- `poverty_universe_est`: supplied estimate of population for whom poverty status is determined; recommended denominator for the poverty share.
- `below_poverty_est`: supplied estimated count below the poverty threshold (numerator).
- `poverty_universe_rate_pct`: 100 × below-poverty estimate / poverty-universe estimate; blank if denominator is zero.
- `total_pop_denominator_rate_pct`: 100 × below-poverty estimate / total-population estimate; shown for comparison, not recommended as the poverty rate.
'''
p=os.path.join(out,'denominator_note.md')
open(p,'w').write(note)
print('wrote',p,'bytes',len(note))