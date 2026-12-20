# Road concentration and estimated population density: Centre County, Pennsylvania

## Finding
Across the county's **41 census tracts**, tracts with more mapped road length per unit of land area generally have higher estimated population per unit of land area. The unadjusted rank association is strong (**Spearman's ρ = 0.905**, two-sided p ≈ 4.3e-16); the untransformed Pearson correlation is **r = 0.761**. However, the association is not robust to land area: the partial correlation between log road density and log population density after controlling for log land area is only **r = 0.082** (p = 0.61). Thus, the large raw density correlation should not be read as an independent relationship between road concentration and population concentration, much less as evidence that roads cause population concentration.

The pattern is clear in road-density quartiles:

| Road-density quartile (low to high) | Tracts | Median road density (km/km²) | Median population density (people/km²) |
|---|---:|---:|---:|
| 1 | 11 | 2.15 | 17.4 |
| 2 | 10 | 4.06 | 142.8 |
| 3 | 10 | 10.43 | 1,240.6 |
| 4 | 10 | 18.27 | 2,668.6 |

For perspective, road-density values range from **1.32 to 37.42 km/km²** and population density from **6.3 to 8,145.6 people/km²**. Both distributions are strongly right-skewed, so the rank statistic is the main summary.

## Data and construction
- `tracts_pa.gpkg`: Centre County tracts selected by state/county FIPS `42`/`027`; Census `ALAND` (land area in m²) is converted to km².
- `roads_pa.gpkg`: mapped road line features attributed to Centre County (`county_geoid = 42027`). Features are projected to **EPSG:26918 (NAD83 / UTM zone 18N)** and their linework is intersected with each tract polygon; clipped lengths are summed in km. All road features in this input subset are included (no class-based weighting).
- `acs_pa.csv`: population estimate joined one-to-one by tract GEOID. The source file does not state an ACS vintage, so none is inferred.
- **Population density** = population estimate / Census land area (people/km²). **Road density/concentration** = summed mapped road length / Census land area (km of roads/km²). CSV values are rounded to six decimals; calculations use unrounded geometry and area values.

The joined table has 41 rows and no missing population estimates or road-density calculations. Roads lying exactly on a tract boundary can be included in both adjacent tract clips; that is a general ambiguity of line-based tract assignment.

## Interpretation and cautions
The positive association is consistent with denser settlement being served by a denser mapped street network. It is not uniform: some tracts with relatively high population density do not rank as highly in road density, and vice versa. The densities share the same land-area denominator, which can strengthen their apparent association. In line with this, after controlling for log land area, the partial correlation between the log densities is near zero (r = 0.082, p = 0.61); road totals and population totals alone are also only weakly associated (Spearman ρ ≈ 0.096). The strong unadjusted density correlation therefore largely reflects the area scaling and does not establish a distinct tract-level road/population relationship. These results describe two **area-normalized** tract measures, not a simple relationship between total roads and total residents. Tract averages also hide within-tract variation, and road coverage/completeness and the unspecified population-estimate vintage limit further inference.

## Deliverables
- `tract_roads_population.csv`: one row per Centre County tract with population estimate, land area, total mapped road length, and both densities.
- This report: methods, summary statistics, and interpretation.
