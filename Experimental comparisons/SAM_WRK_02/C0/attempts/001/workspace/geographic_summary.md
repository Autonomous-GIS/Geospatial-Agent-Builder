# King County terrain steepness by 2024 land cover

## Geographic scope

The analysis covers **King County, Washington (GEOID 53033)**, using the King County feature in the supplied `counties.geojson`. The county extends approximately from **47.087° to 47.780° N** and **122.538° to 121.068° W**, from the Puget Sound lowlands west of the Cascade crest into the mountainous eastern county. Raster cells were assigned to the county by a pixel-center-in-polygon rule. The reported pixel area includes mapped water and other nonforest classes; it is not a measure of land-only area.

## Results

Across **6,358,059** valid 30 m cells (5,722.3 km²), cells mapped as forest classes **41, 42, and 43** (deciduous, evergreen, mixed forest) have a mean terrain slope of **19.66°**, versus **7.48°** for all other valid land-cover classes. The forested-minus-other mean difference is **12.17°**. Median slope is **19.21°** in forest and **3.00°** elsewhere; the 90th percentiles are **36.20°** and **25.04°**, respectively.

A slope of at least 15° occurs in **59.8%** of forest cells and **15.8%** of other cells. At least 30°: **24.0%** of forest and **7.2%** of other cells. Forest cells comprise **59.2%** of valid analyzed area.

This is a descriptive spatial comparison, not evidence that forest cover causes steeper terrain. Land cover and terrain co-vary geographically: the eastern mountainous part of the county has more forest and steeper relief, while developed lowlands and water are concentrated farther west. The overall class-group contrast therefore reflects both terrain and where each cover type occurs.

## Reading the CSV

`king_terrain_cover.csv` reports summary rows for forest, other classes, and all valid cells. Area is pixel count × 900 m²; slope distribution columns are percentages within each row. Slope bins use degrees: <5, 5–<15, 15–<30, and ≥30. “Other” includes water, wetlands, developed, and all other valid mapped classes. Woody wetlands (class 90) are not included in the strict forest grouping.
