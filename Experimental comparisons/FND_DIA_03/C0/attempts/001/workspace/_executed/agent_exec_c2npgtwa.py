import os
W=os.environ['AGENT_WORKSPACE']
text='''# Recovery note: Miami-Dade County median household income

## Conclusion

A defensible Miami-Dade County median household income **cannot be recovered from the supplied tract-level median estimates alone**. The data support several county-wide summaries of tract medians (shown in `aggregation_comparison.csv`), but none is the median household income of the county. Do not report any of those proxy values as the county median.

A county median is the 50th percentile of **household incomes across households**. A tract median is only one point from each tract's income distribution. Medians cannot generally be averaged or recombined to recover a pooled median; knowing each tract median does not reveal how many households lie on either side of it, nor how far apart incomes are within each tract. Different household income distributions can have the same tract medians but yield different county medians.

## What was supplied and checked

- `acs_fl.csv` has 5,160 Florida tract rows and includes an estimated tract median household income, total population estimate, poverty-universe estimate, and poverty count. It does **not** provide tract household counts or income distribution bins, and the file does not identify an ACS vintage or include margins of error/other uncertainty measures.
- Miami-Dade was selected using state FIPS 12 and county FIPS 086 (`12086`). There are 707 rows; all 707 GEOIDs match Miami-Dade tracts in `tracts_fl.gpkg`.
- Of the 707 tract records, 690 have a nonmissing median household income estimate and 17 do not. The 17 missing records include nine tracts with zero estimated population. The 690 included tracts account for 2,709,320 of the 2,738,356 summed population estimate in the county rows (98.94%). The population totals are not household counts.

## Interpreting the alternatives

`aggregation_comparison.csv` reports four reproducible summaries of the 690 available tract medians: an unweighted median, unweighted mean, population-weighted mean, and population-weighted median. They answer different descriptive questions about the set of tract estimates, not the target question about the county's household-income distribution. In particular, population weighting is only a proxy weighting scheme here: the population estimate counts people, not households. The weighted alternatives also omit the 17 records whose income estimate is missing.

The target county statistic is included as a row with a blank estimate and an explicit unrecoverable status rather than assigning it one of the proxies. A defensible value would require a direct county-level estimate for a specified data vintage (with its uncertainty), or sufficient household-income distribution/count data to pool the tracts using appropriate household-based methodology. No such direct estimate or distributions are in the supplied files, so this note does not invent or externally supplement a value.
'''
with open(os.path.join(W,'recovery_note.md'),'w') as f:f.write(text)
print(os.listdir(W)); print(open(os.path.join(W,'aggregation_comparison.csv')).read().splitlines()[0]); print('note bytes',os.path.getsize(os.path.join(W,'recovery_note.md')))