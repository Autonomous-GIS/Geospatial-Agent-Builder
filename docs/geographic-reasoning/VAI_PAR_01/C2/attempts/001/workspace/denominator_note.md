# Centre County poverty estimates: denominator comparison

## Decision

For a poverty **rate**, the standard denominator is the population for whom poverty status is determined. The input field `poverty_universe_est` appears intended to represent that population; **the file does not include source documentation that confirms the field definition**. Conditional on that interpretation, `below_poverty_est / poverty_universe_est × 100` is the suitable measure, rather than dividing by all residents. The latter is a distinct measure—estimated people below poverty as a share of total population—not the conventional poverty rate.

The denominator-based result is therefore the preferred candidate for a public-health report only after confirming the field definition and resolving the tract-level anomaly below. The point estimate alone is not publication-ready on the supplied evidence.

## Calculations

The input contains 41 Centre County census-tract records. They have unique GEOIDs and match the 41 Centre County GEOIDs in the supplied `tracts` layer one-to-one; the boundary layer was used only to check coverage, not to redistribute counts. The table's three count fields are nonnegative integer-valued estimates; the below-poverty estimate does not exceed either supplied denominator in any tract.

Summing the supplied tract estimates gives 22,319 below poverty, 136,787 in the purported poverty universe, and 158,576 total population.

- **Poverty-universe denominator:** 16.32% (22,319 / 136,787 × 100).
- **Total-population denominator:** 14.07% (22,319 / 158,576 × 100). Use only if the intended question is the share of all residents estimated below poverty.

These are pooled county ratios computed from summed counts, not means of tract percentages. For comparison, the unweighted tract means are 18.56% across the 40 tracts with a positive poverty-universe denominator (the zero-denominator tract is undefined) and 15.21% using total population. Those means describe average tract rates, not a county population rate.

## Data-quality caveats

Tract **42027011202** has a total-population estimate of 3,879, but `poverty_universe_est = 0` and `below_poverty_est = 0`. Its poverty-universe rate is undefined, not zero. The pooled ratio shown above includes the input values as supplied, so this row adds zero to both sums; it is conditional because the supplied files do not establish that this is a valid empty universe rather than missing or erroneous data. Verify it with the source before using the pooled estimate.

Two additional tracts have poverty-universe denominators below 100: **42027012100** (20; 20 below poverty, yielding 100%) and **42027012200** (55; 0 below poverty, yielding 0%). These are flagged for verification and cautious interpretation. The <100 flag is a simple diagnostic, not a universal suppression or reliability threshold.

## Scope and limitations

The supplied CSV labels these values as estimates but provides no source/agency, estimate period, poverty-threshold definition, source geography vintage, margin of error, confidence interval, or suppression/reliability metadata. The file's labels support a likely interpretation of the numerator and candidate denominator, but not independent verification of their semantics or comparability. Consequently, this is an arithmetic denominator comparison, not an independently source-validated or uncertainty-adjusted public-health estimate. The CSV explicitly marks period, vintage, and uncertainty as not supplied. Rates are percentages (scale 100) and are calculated from unrounded counts; a blank poverty-universe rate denotes a zero denominator. Area-level differences are descriptive and do not imply individual risk or causation.
