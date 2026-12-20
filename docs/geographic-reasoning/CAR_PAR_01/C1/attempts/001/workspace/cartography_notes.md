# Cartography notes — Pima County terrain relief

## Deliverables
- `pima_terrain_map.png` — elevation-tinted shaded relief with a Pima County boundary, Arizona locator, scale bar, and legend.
- `parameter_comparison.png` — identical area and elevation tint shown with two illumination altitudes.

## Source and coverage
- Elevation: supplied `elevation_az.tif`, a single-band Float32 GeoTIFF, EPSG:4269 (NAD83 geographic), approximately 1 arc-second pixel spacing; nodata `-9999`.
- County limits and locator: supplied `counties.geojson`; Pima County selected by county name and Arizona counties used for the locator.
- Elevation band has no declared unit metadata. Values within Pima range from about 201 to 2789. Their magnitude is consistent with meters for the local terrain, so the legend and processing assume meters; this is an informed inference, not verified source metadata.

## Processing and display
- Reprojected once from geographic NAD83 to **NAD83 / UTM zone 12N (EPSG:26912)**, an appropriate local projected CRS. Bilinear resampling to a 60 m square display grid was used; the supplied 1-arc-second source is roughly 26–31 m at this latitude. The 60 m grid is a display-scale generalization, not additional source detail.
- Working extent includes an 8 km margin beyond the county to support neighborhood derivatives. Elevation tint is clipped to the Pima County polygon for the map; the county outline is drawn above the raster.
- Hillshade was computed from projected elevation gradients (horizontal and vertical distances in meters), using a single directional light, azimuth clockwise from north. Illumination is treated as a visualization, not elevation data. A relative illumination tone multiplier is used to retain neutral brightness on flat terrain.
- Main map: azimuth **315°**, altitude **45°**, vertical scale **1×**.
- Comparison: same settings and color treatment, with altitude **30°** versus **60°** (azimuth **315°**, vertical scale **1×** in both). Lower altitude increases shadow/contrast and emphasizes relief; higher altitude gives shorter shadows and more even illumination.
- Elevation palette progresses from warm lowland tones through muted greens to pale high elevations. Legend range: 200–2,900 (inferred meters); values outside display limits are color-clipped.

## Checks and caveats
- Confirmed county geometry, source CRS, transform, resolution, nodata, and Pima elevation range. Derivatives were calculated in a projected metric grid and raster display was masked to county geometry.
- Elevation units, vertical accuracy, acquisition date, and processing history are not specified in the supplied raster metadata. Treat elevation labels as inferred, not authoritative. Unit uncertainty affects relief steepness: if elevations are not meters, vertical scaling should be revisited before analytical use.
- These are cartographic PNGs rather than analysis rasters. The 60 m resampling, interpolation, palette, and illumination affect appearance; shaded brightness does not encode height. Use the source DEM and independently verified units for quantitative analysis.
