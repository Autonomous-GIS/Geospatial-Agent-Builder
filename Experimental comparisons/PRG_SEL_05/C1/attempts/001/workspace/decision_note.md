# Decision note: King County tract-to-road proximity

## Measure and choice
For each of 495 King County census tracts, `results.csv` reports the planar shortest distance from the Census `INTPTLAT`/`INTPTLON` internal point to a mapped road `LineString`. It uses all 374,761 road features in the supplied Washington road layer, including any road classes represented there; it is not a filtered “major roads” measure. Inputs are `tracts_wa.gpkg` (tract polygons, EPSG:4326) and `roads_wa.gpkg` (lines, EPSG:4326). A data vintage was not apparent in the supplied layer attributes.

The coordinates and roads were projected to WGS 84 / UTM zone 10N (EPSG:32610; metres). For 495 origins against 374,761 roads, GeoPandas' spatial-indexed nearest-geometry join is appropriate and avoids an all-pairs calculation. The exact planar geometry distance allows the nearest point to fall between road vertices. Output includes distance in metres and kilometres, tract ID/name and land/water area, internal-point coordinates, nearest road identifiers/available attributes, and `nearest_tie_count`; equal-distance ties are selected deterministically by lexical road ID/name.

## Results and validation
Median distance is 32.10 m (mean 65.87 m; range 0.03–3,936.06 m). Ten tract locations have two tied nearest road features. A deterministic 25-tract subset was independently checked using index-free point-to-every-road geometry distances: maximum absolute difference was 0.000000 m (1 µm tolerance). The output has 495 unique GEOIDs and no missing distance or nearest road ID. As a boundary-scope check, the selected nearest road ID and distance for each tract matched exactly when recomputed against only the 66,653 King County-coded roads. `test_analysis.py`: 4 passed, covering segment distance, brute-force agreement, ties, projected-CRS enforcement and empty road inputs.

## Interpretation limits
An internal point represents a tract as one location; it is neither the polygon centroid nor a population-weighted location and says nothing about within-tract access. Distances are straight-line point-to-road-centerline distances—not walking/driving distance, travel time, crossings, barriers or road-network connectivity. An unmapped road is outside the comparison; the inventory’s accuracy and completeness are not documented. Very small distances are geometric proximity, not positional accuracy. `FULLNAME`/`RTTYP` are unavailable on some nearest records; `LINEARID` is populated throughout.

Run: `python analysis.py` (or supply `--tracts`, `--roads`, `--output`, `--reference-size`). Requires GeoPandas, Shapely, NumPy and pandas.
