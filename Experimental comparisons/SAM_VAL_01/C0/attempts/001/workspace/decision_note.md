# King County tract association check

Tract-level Spearman rank correlations compare estimated median household income with the estimated poverty rate (below-poverty estimate / poverty-universe estimate). The poverty rate, rather than the raw count below poverty, makes tract poverty comparable across different population sizes.

The countywide association is negative (ρ = -0.643, n = 493, two-sided p = 8.04e-59). It is also negative north of the median tract latitude (ρ = -0.661, n = 247, p = 2.36e-32) and south of or at that latitude (ρ = -0.657, n = 246, p = 8.11e-32). Thus, in these tract-level data, higher estimated income tends to accompany a lower estimated poverty rate both countywide and in each latitude half.

The split uses the median latitude (47.5798212 degrees) of King County tract representative points (INTPTLAT): North is strictly above it; South includes the median and all lower latitudes. Correlations use complete eligible records; one tract with missing income and a zero poverty denominator is excluded, and the median latitude is calculated from all county tracts. P-values are nominal and do not account for spatial dependence. These ecological associations are not causal or household-level conclusions.
