# Terrain steepness and land-cover relationships

> C2 research-supported, reusable GIScience knowledge. Specialty: terrain steepness and land-cover relationships. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Slope is derived from elevation gradients; it is not elevation itself. Its numerical value depends on DEM cell spacing, horizontal/vertical units, smoothing, edge handling and derivative algorithm. A classified land-cover raster represents discrete categories; its class codes are labels, not ordered continuous variables.

## 2. Geographic reasoning
A steepness threshold should represent a substantive process such as erosion risk, accessibility or development constraint. Comparing plausible thresholds reveals whether claims are stable; a threshold change is not proof of change on the ground. A terrain-cover relationship is a spatial co-occurrence, not a causal estimate of why development occurred.

## 3. Method selection
Derive slope in a physically appropriate local coordinate/vertical system with a documented algorithm and report degrees versus percent grade. For continuous DEMs use defensible interpolation when regridding; for categorical cover use nearest-neighbor or other categorical-preserving resampling. Analyze on a common grid/footprint, considering fractional border pixels for narrow zones.

## 4. Tools and resources
Rasterio/GDAL for windowed alignment, masks, resampling, slope where available; NumPy for joint masks; rasterstats or exactextract for zonal counts. Preserve source grid metadata and NoData.

## 5. Domain safeguards
Do not derive slope from longitude/latitude degree spacing as if it were meters, compare incompatible elevations/datum, interpolate nominal land-cover codes, or treat missing DEM as flat terrain.

## 6. Adaptive verification and interpretation
Report usable intersection area separately from county area and land-cover area. Check raster transform, CRS, shape, masks and resolution; calculate coverage of development and slope thresholds on only mutually valid cells. Test at least two threshold values and discuss how grid choice changes the result.

## Research provenance
- Peer-reviewed: [Zevenbergen & Thorne (1987), terrain derivatives](https://doi.org/10.1002/esp.3290120107)
- Peer-reviewed: [Stehman & Foody (2019), land-cover product accuracy](https://doi.org/10.1016/j.rse.2019.05.018)
- GitHub implementation: [python-rasterstats rasterization and zonal methods](https://github.com/perrygeo/python-rasterstats)
- GIS Stack Exchange practice discussion (non-authoritative): [Raster cell inclusion boundary decisions](https://gis.stackexchange.com/questions/411410/how-rasterstats-function-works/411435)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
