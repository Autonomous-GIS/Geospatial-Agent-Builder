# Decision note: Centre County land-cover map

## Method
The Centre County polygon was selected from `counties.geojson`, reprojected to the land-cover raster CRS (EPSG:5070), and used to clip the categorical raster. The map and `map_data.csv` summarize the valid raster cells inside the county. Areas use the raster cell area (900 m² per cell); percentages use all mapped cells as the denominator.

## Simplification
Raster values were grouped as follows: **Developed** = 21, 22, 23, 24; **Forest** = 41, 42, 43; **Water** = 11; **Other** = 31, 52, 71, 81, 82, 90, 95. These are commonly used NLCD-style class codes. Other intentionally combines barren, shrub/scrub, grassland, pasture/crops, and wetland classes; water is open water only. Any unexpected valid codes are included in Other.

## Interpretation and limits
This is a categorical overview, not a parcel or habitat map. The input raster has 30 m cells and does not expose a year or product citation in its metadata, so the map should not be treated as a dated/current land-cover estimate or as independently validated NLCD data. Mixed pixels and classification error are unavoidable; area figures are pixel-count estimates. County edges follow the supplied boundary and may differ slightly from other boundary vintages.
