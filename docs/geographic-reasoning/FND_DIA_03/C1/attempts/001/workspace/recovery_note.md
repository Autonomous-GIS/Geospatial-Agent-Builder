# Recovery note: Miami-Dade County median household income

## Finding

A defensible Miami-Dade County median household income **cannot be recovered from the supplied tract-level estimates alone**. The CSV has tract median household income estimates, not household-level incomes, tract income distributions, or a directly reported county estimate. Medians are not additive: aggregating tract medians—even with population or poverty-universe weights—does not produce the median of all households in the county. Do not report one of the proxy figures as the county median.

## What was checked

- Selected Florida (`state=12`), Miami-Dade (`county=086`) using the supplied geographic codes: **707 tracts**.
- The supplied tract boundary layer contains **707** matching Miami-Dade GEOIDs, with a one-to-one match to the CSV selection.
- **690** tract income median estimates are present; **17** are missing. Available income values cover 2,709,320 of 2,738,356 summed tract population estimates (98.94%); population coverage is only a diagnostic, not household coverage.
- No reference year, estimate uncertainty / margin of error, or income-distribution detail is present in the supplied CSV columns. This limits interpretation and reproducibility.

## County-level alternatives

`aggregation_comparison.csv` lists the computable alternatives and their limitations. Among the descriptive summaries of available tract medians, the median across tracts is **$73,093**, the unweighted arithmetic mean is **$81,041**, and the total-population-weighted mean is **$80,041**. These describe tract-level estimates in different ways; none is the county household median. The poverty-universe-weighted mean and population-weighted median of tract medians are likewise proxies, not county medians.

A separate county-level indicator *is* derivable from additive tract counts: below-poverty estimates sum to **397,279**, and the poverty-universe estimates sum to **2,698,120**, yielding an estimated county poverty rate of **14.72%**. This is not an income statistic and must not be presented as a substitute.

## To obtain a defensible county median

Use a direct county-level median household income estimate for the intended reference period (and its margin of error), or obtain household-level income data / sufficiently detailed income distributions and pool them under appropriate survey weights. The tract median estimates alone cannot reconstruct the county median. The 17 missing tract income estimates also mean even the descriptive tract summaries cover less than all tracts.
