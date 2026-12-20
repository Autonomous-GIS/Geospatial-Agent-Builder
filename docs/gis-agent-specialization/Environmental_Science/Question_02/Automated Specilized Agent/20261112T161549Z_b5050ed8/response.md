## Comparison

The **broad regional pattern is similar** in both surfaces: higher estimated annual PM2.5 across much of the south, and lower values in the north and north-central part of the mapped area. The 8-neighbor surface is modestly higher overall, but not everywhere; changing the neighbor count alters local patches more than the broad pattern.

I compared the two supplied rasters across their **43,766 shared valid cells**. They have the same EPSG:5070 grid, mask and approximately 2.26-km cell size. The metadata describes them as screening interpolations within the training-site convex hull, based on 2024 annual AQS monitor values.

| Common-cell summary | 4 neighbors | 8 neighbors |
|---|---:|---:|
| Mean raster value | 6.17 µg/m³ | 6.26 µg/m³ |
| Median raster value | 5.99 µg/m³ | 6.07 µg/m³ |

The cellwise correlation is **0.978**. The 8-neighbor estimate is higher in about **71% of cells**; the average change (8 minus 4) is **+0.089 µg/m³**, and the mean absolute change is **0.147 µg/m³**. About **20% of cells differ by more than 0.25 µg/m³**, but about **2% differ by more than 0.5 µg/m³**. The largest cell-level changes are localized—approximately +1.43 and −0.94 µg/m³ in nearby cells around 39.7°N, 74.6°W—rather than a uniform regional shift.

The raster minimum is about **3.96 µg/m³** in both versions; the maximum is about **10.02 µg/m³** with four neighbors and **10.01 µg/m³** with eight. In a coarse split by raster rows, the mean change is about **+0.01 µg/m³ in the northern half** and **+0.13 µg/m³ in the southern half**. These are summaries of interpolated cells, not monitor averages or population-weighted exposure estimates.

[View the two surfaces and their difference](workspace/idw_4_vs_8_comparison.png)

## Assumptions that matter most

- **Neighbor count and IDW power:** The metadata specifies power 2 for both surfaces. IDW weights observations by distance, so increasing the neighbor count changes which monitors influence each cell and usually expands the effective neighborhood. That often reduces local contrasts, but can shift a cell either upward or downward depending on the additional monitors.
- **Distance and monitor coverage:** IDW assumes values are more similar at shorter distances, without representing directional processes such as wind, or barriers and terrain. The 69 training sites are unevenly spaced, so the same neighbor count can span a larger area where monitors are sparse. The convex-hull mask avoids estimates outside the training-site hull, but does not eliminate gaps or weak support within it.
- **Distance metric:** The rasters use EPSG:5070, but the metadata does not specify the distance calculation in detail. If planar distances in that CRS were used, they impose isotropic distance decay; the projection is equal-area, not distance-preserving.
- **Temporal and observational support:** These are interpolations from 2024 annual monitor values, not direct measurements at each raster cell. They do not describe daily or seasonal episodes, or by themselves establish exposure or cause.

The metadata lists **18 withheld monitors**, but their measurements are not among the supplied files. This comparison therefore shows sensitivity to neighbor count, **not which surface predicts better**. Assessing that would require comparing both surfaces against those withheld 2024 observations using the same temporal definition.
