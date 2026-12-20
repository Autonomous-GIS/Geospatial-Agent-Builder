# Centre County tract joint screen

## Result
The screen identifies **14 of 41** Centre County census tracts as above the county tract median on both estimated poverty rate and developed-land share. The strict county medians are **0.08660613** (8.6606%) for poverty and **0.36865672** (36.8657%) for developed-land share. The CSV and GeoPackage contain all 41 county tracts, including the individual threshold flags and the joint indicator; filter `joint_screen == True` for the selected set.

## Inputs and geographic join
- `acs_pa.csv`: filtered to Pennsylvania (`state = 42`) and Centre County (`county = 027`); joined by 11-character tract `GEOID`.
- `tracts_pa.gpkg`: tract boundaries filtered to GEOIDs beginning `42027`. All 41 ACS records matched one-to-one to a boundary.
- `landcover_pa.tif`: 30 m land-cover raster in EPSG:5070. Boundaries were reprojected to the raster CRS for pixel counting.

## Measures and thresholds
- **Estimated poverty rate** = `below_poverty_est / poverty_universe_est`. A zero or missing poverty universe is treated as undefined (not zero); undefined rates are excluded from the poverty median and cannot pass the poverty threshold. The median is the ordinary median (50th percentile) of available tract rates, unweighted by population.
- **Developed-land share** = count of in-tract raster cell centers classified as developed (codes 21, 22, 23, or 24) divided by count of in-tract cell centers with valid land-cover codes, excluding code 0 (NoData) and code 11 (open water). This represents share of classified non-water land, not a population-weighted measure. Pixel counts were made with a center-in-polygon rule (`all_touched=False`); every valid cell has equal area because the raster is 30 m.
- For each measure, the county tract median is computed independently over available tract values. `above_median` means strictly greater than the median; equality does not qualify. `joint_screen` is true only when both flags are true.

## Output fields
`poverty_rate` and `developed_share` are proportions on [0,1]; corresponding county medians are repeated per tract for transparent thresholding. `developed_pixels` and `land_pixels` are pixel counts used in the developed share. The GeoPackage includes the same attributes and tract geometries (source CRS EPSG:4326); the CSV is nonspatial.

## Interpretation / limits
This is a relative screening, not a statistical significance test or causal assessment. Estimates are used as supplied; no uncertainty bounds or margins of error were present in the inputs. Raster cell counts are a discrete approximation to tract land area, and the treatment of water and NoData is as defined above.
