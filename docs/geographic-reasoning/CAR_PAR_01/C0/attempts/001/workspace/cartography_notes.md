# Pima County terrain-relief map — cartography notes

## Deliverables
- `pima_terrain_map.png` — finished county relief map.
- `parameter_comparison.png` — controlled comparison of two hillshade settings.

## Inputs and processing
- **Elevation:** `elevation_az.tif` (single-band Float32, EPSG:4269 / NAD83 geographic coordinates; source nodata −9999). Values within the county range from about **201 to 2,782 m**; elevation units are interpreted as metres from the supplied values.
- **Boundary:** `counties.geojson`, selecting Pima County by GEOID **04019** (Arizona, county 019). The county outline is used to mask the terrain and is drawn on top for legibility.
- **Projection:** NAD83 / UTM zone 12N (**EPSG:26912**), appropriate for this location and for preserving local shape and scale.
- **Raster handling:** Elevation was bilinearly reprojected onto a 150 m projected grid for rendering, then clipped to the county polygon. The supplied elevation raster was not modified. The 150 m output is a cartographic resampling, not a claim of source accuracy.
- **Hypsometric tint:** A continuous muted desert/earth elevation palette (sand, sage, ochre, pale highlands), with a shared fixed display range of 200–2,800 m across both maps. The legend is in metres.

## Relief settings compared
Both comparison panels keep the same terrain, elevation palette/range, projection, extent, boundary, and scale; only hillshade illumination/exaggeration changes.

| Setting | Azimuth | Altitude | Vertical exaggeration | Visual effect |
|---|---:|---:|---:|---|
| A — balanced, oblique light | 315° | 40° | 1.0× | Moderate modelling with relatively even detail and restrained shadowing. |
| B — low, stronger relief | 270° | 25° | 1.6× | More emphatic slope contrast and deeper shadows; visually dramatic but can obscure detail on shaded slopes. |

The finished map uses a gently enhanced variant of A (**315° / 40° / 1.25×**) to make the county's mountain blocks and intervening basins read clearly without the heavier shadowing of B. The Tucson basin and surrounding ranges are identified for orientation. A north arrow and 20 km scale bar are included.

## Reading cautions
Hillshade is directional: changing illumination reverses or suppresses the apparent prominence of some slopes, so it should be read with the elevation tint rather than as elevation data by itself. The rendering is intended for visualization, not surveying or navigation. County geometry and DEM resolution/accuracy are inherited from the supplied files; no independent boundary or elevation validation was performed.
