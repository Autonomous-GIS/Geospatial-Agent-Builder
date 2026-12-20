# King County poverty and mapped-road concentration

## Finding
Across 494 King County tracts with a nonzero ACS poverty universe, poverty rate has a positive, moderate unweighted association with mapped road density. Pearson *r* is **0.345** within tract, **0.339** in a 1-km buffer, and **0.309** in a 5-km buffer (Spearman ρ: 0.344, 0.358, 0.292). Thus the association does not reverse, but becomes somewhat weaker at the broader context scale; the 1-km result is nearly the same as the within-tract result. These are descriptive associations, not causal effects. Conventional correlation p-values are not used for inference because tracts are spatially dependent and ACS uncertainty estimates were not supplied.

## Geographic meaning and method
Poverty rate is estimated persons below poverty divided by the tract poverty universe. Road concentration is total mapped road-line length intersecting a tract or its Euclidean buffer, divided by that support's projected area (km²); outputs are km of road/km². All line features are included. Supports and lengths were measured in UTM 10N (EPSG:32610); buffer road lines outside King County were included. Buffers overlap, so their road totals are not unique regional road stock. Tract geometries/areas include water; the denominator is total polygon area, not land-only area.

Within-tract density reflects local concentration, strongly affected by tract boundaries, compactness, and settlement form. Buffers mix a tract with its surroundings and smooth local geometry; 5 km reaches across more tract and often county boundaries. A modest attenuation therefore indicates sensitivity of magnitude to geographic context, not evidence that the association disappears. It is consistent with urbanization/settlement structure contributing to both measures; it does not establish unequal access or infrastructure causation.

A leverage check excluding the five smallest-area tracts (each ≤0.146 km²) reduced Pearson *r* to 0.310 within tracts, 0.328 at 1 km, and 0.285 at 5 km—still positive. The tiny tract 53033005304 has 47.2% estimated poverty and 39.5 km/km² local road density, illustrating why small-unit geometry matters.

## Scope and files
The supplied inputs have no vintage metadata or ACS margins of error; road completeness/class coverage is also undocumented. One special tract (53033990100) has a zero poverty universe: it remains in `results.csv` with a blank poverty rate and is excluded from correlations. `analysis.py` reproduces the tract-level calculations and prints the summaries. Results are equally weighted by tract, not by population.
