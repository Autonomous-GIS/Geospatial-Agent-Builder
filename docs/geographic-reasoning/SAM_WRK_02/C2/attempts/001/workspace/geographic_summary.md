# Geographic summary — terrain steepness by 2024 land cover, King County, Washington

## Finding

For valid land-cover pixel centres within King County, forest-class cells (classes 41, 42 and 43) are steeper in this terrain analysis than the combined set of all other valid classes. The forest median slope is **19.30°**, versus **3.09°** for other classes (difference **16.21°**). Mean slope is **19.73°** versus **7.53°** (difference **12.20°**). The 90th percentiles are **36.10°** and **25.04°**, respectively.

| Group | Included area (km²) | Share | Cells | Mean | Median | 90th percentile | 95th percentile |
|---|---:|---:|---:|---:|---:|---:|---:|
| Forest classes (41–43) | 3,388.44 | 59.2% | 3,764,931 | 19.73° | 19.30° | 36.10° | 39.84° |
| Other valid classes | 2,333.82 | 40.8% | 2,593,128 | 7.53° | 3.09° | 25.04° | 33.51° |

The comparison represents **5,722.25 km²** in **6,358,059** land-cover cells. Evergreen forest (class 42) is the largest forest class, covering **2,922.20 km²**. “Other” is heterogeneous: it includes developed land, open water, shrub/scrub, grassland, agriculture, barren land, snow/ice, and wetland classes; it is not synonymous with urban land.

## Geographic interpretation and limits

King County spans Puget lowlands around Seattle in the west to Cascade foothills and mountain terrain in the east. The higher forest-cell slopes are consistent with forest cover being more prevalent in uplands, while developed, water, and some agricultural classes are common in flatter lowlands. This is a spatial association, not evidence that forest cover causes steep terrain; the classes are not matched for location, elevation, or other factors.

“Forested” is defined narrowly as standard classes 41 (deciduous), 42 (evergreen), and 43 (mixed). Class 90 (woody wetlands) is reported separately and counted as “other”; treating it as forested would change the grouping. Class labels follow conventional NLCD-style codes because the supplied land-cover raster has no embedded legend or identifying tags. The task-provided 2024 date is used, but the file does not independently establish the product or year.

Slope values are conditional on assuming the elevation raster's untagged numeric elevations are metres. Its vertical unit, datum, surface type, accuracy, and acquisition/provenance are not documented in the supplied raster. See `methods.md` for details. A diagnostic map was visually checked for gross clipping or alignment artifacts; this is not an independent terrain reference.
