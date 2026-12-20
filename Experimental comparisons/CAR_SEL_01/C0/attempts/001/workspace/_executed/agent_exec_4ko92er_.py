import os
out=os.environ['AGENT_WORKSPACE']
text='''# Miami-Dade County tract-level income map

## Deliverables

- `miami_income_map.png` — report-ready choropleth (2703 × 2101 px).
- `mapped_values.csv` — one record for each of 707 Miami-Dade census tracts.
- `map_metadata.md` — this methods and source note.

## Measure and geography

The mapped measure is `median_household_income_usd_est`, the supplied estimated median household income in U.S. dollars. The geography is census tracts in Miami-Dade County, Florida (state FIPS `12`, county FIPS `086`). Source data identifies these tracts with 11-digit GEOIDs beginning `12086`.

The estimate table (`acs_fl.csv`) and tract polygons (`tracts_fl.gpkg`) were matched by the 11-digit `GEOID`. The join was one-to-one: 707 estimate records matched 707 polygons. All 707 tracts are retained in the CSV; 690 have a reported income estimate and 17 have no estimate. Missing estimates are not imputed and are shown in gray on the map.

## Classification and map reading

The five colored classes are quintiles (equal-count groups) of the 690 nonmissing tract estimates. The estimated quantile cut points are **$50,318.8, $65,778.6, $80,891.6, and $105,788.0**. Because the supplied estimates are whole-dollar values, the legend displays inclusive whole-dollar ranges:

| Map class | Number of tracts |
|---|---:|
| $7,969–$50,318 | 138 |
| $50,319–$65,778 | 138 |
| $65,779–$80,891 | 138 |
| $80,892–$105,788 | 138 |
| $105,789–$250,001 | 138 |
| No estimate | 17 |

The breaks are based only on reported tract values in this county; they are not thresholds intended for comparison with another county or year. The displayed **$73,093** is the unweighted median of reported tract-level estimates, not a countywide household median or a population-weighted statistic.

## Sources, processing, and caveats

- Estimate attributes: supplied `acs_fl.csv` (`NAME`, `GEOID`, `median_household_income_usd_est`, `total_population_est`).
- Boundaries: supplied `tracts_fl.gpkg` (`GEOID` and polygon geometry; source CRS EPSG:4326).
- The mapped polygons were projected to **NAD83 / Conus Albers (EPSG:5070)** for display. No external basemap or data were added.
- The source files do not specify an estimate vintage, reference period, dollar-year, margin of error, or detailed provenance. Those details should not be inferred from the input filename. The map therefore reports the supplied values as estimates and explicitly notes that vintage is unspecified.
- Census tract estimates describe areas, not individual households. Census tracts vary in area and population; the map gives each tract one visual class, so large rural tracts occupy more map area than dense urban tracts.

## CSV fields

- `GEOID` — 11-digit Census tract identifier; use as text to preserve leading zeros.
- `tract_label` — tract name/label from the estimate file.
- `median_household_income_usd_est` — mapped estimate; blank for the 17 missing values.
- `total_population_est` — supplied contextual population estimate (not used in the income classification).
- `map_class` — legend class assigned to the estimate, or `No estimate`.
'''
with open(os.path.join(out,'map_metadata.md'),'w',encoding='utf-8') as f:f.write(text)
print([(x,os.path.getsize(os.path.join(out,x))) for x in ['miami_income_map.png','map_metadata.md','mapped_values.csv']])