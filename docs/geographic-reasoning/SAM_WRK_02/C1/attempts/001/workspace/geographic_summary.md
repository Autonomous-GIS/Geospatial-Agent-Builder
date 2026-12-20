# Geographic summary: terrain steepness by 2024 land cover, King County, Washington

## Scope and interpretation

This is a countywide pixel-level comparison of the supplied 2024 land-cover raster and elevation raster, summarized over King County (Washington county GEOID 53033). The analysis grid is the land-cover raster's EPSG:5070 equal-area grid at 30 m. County membership is assigned by raster-cell center. Values represent sampled land-cover/elevation overlap, not population-weighted or parcel-weighted estimates.

Forested means land-cover class codes **41, 42, or 43** (deciduous, evergreen, or mixed forest codes). “Other land cover” combines every other nonzero land-cover code, including developed, agricultural, water, wetland, shrub, grass, and barren classes. Class 0 is treated as NoData. The DEM's elevation units are not identified in its raster metadata; meter elevations are assumed based on the values and regional context, and this assumption affects the slope calculation.

## Countywide comparison

The valid overlap covers **5,722.3 km²** (6,358,059 30 m cells). Forest codes account for **3,388.4 km² (59.2%)**. Their mean slope is **19.81°**, versus **7.54°** in other land-cover areas—a difference of **12.27°**. Median slopes are **19.39°** and **3.02°**, respectively (difference **16.37°**). The 90th-percentile slopes are **36.43°** for forest and **25.23°** for other cover. The full set of distribution and area statistics is in `king_terrain_cover.csv`.

## Broad west–east context

For a coarse geographic view, King County was split at the midpoint of its EPSG:5070 easting bounds (not a named place or ecological boundary). In the western half, forested area had a mean slope of **12.58°** versus **3.87°** for other cover; forest made up **37.9%** of valid sampled area. In the eastern half, the corresponding means were **23.42°** and **21.68°**, and forest accounted for **82.4%**. This split is only descriptive; the table reports the exact statistics and area denominators.

## What the comparison supports

In this raster pairing, forest-coded areas are substantially steeper on average than the combined nonforest category countywide. The result is a spatial association, not evidence that forest cover causes steep terrain. Forest is geographically concentrated in less-developed, more elevated eastern terrain, while the nonforest group mixes many classes and includes extensive developed lowlands; location and land-cover composition therefore confound the aggregate contrast. The east–west split helps expose broad spatial context but does not control for finer-scale location, elevation, or individual nonforest class.

## Limitations

Slope is calculated from a resampled elevation surface and is sensitive to DEM resolution, interpolation, and the assumed vertical units. The source rasters' product provenance, acquisition date, and vertical datum are not documented in their available metadata. The 30 m summaries smooth fine terrain, and raster-cell center boundary assignment may omit a small fraction of cells intersecting the county boundary. No uncertainty intervals or causal/statistical significance claims are made; the pixels are spatially autocorrelated and not independent samples.
