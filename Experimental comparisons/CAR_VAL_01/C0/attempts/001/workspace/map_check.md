# King County land-cover data check

## Deliverables and scope

- `king_landcover_map.png` maps the supplied Washington land-cover raster clipped to King County, selected by `GEOID=53033` (not King County, Texas, `GEOID=48269`).
- `king_landcover_areas.csv` reports cell counts and areas for the 16 observed nonzero classes, plus a total row.
- The supplied boundary file contains the King County feature and its `CENSUSAREA` attribute; the raster is a single-band `uint8` grid, 30 m by 30 m, in `EPSG:5070`. The only raster tag is `AREA_OR_POINT=Area`.

## Results and consistency checks

- Rasterizing the King polygon by pixel center yields **6,358,059 classified cells**. No zero/nodata cells occur among those selected cells. At 900 m² per cell, their total is **5,722.2531 km² (2,209.374 sq mi)**.
- The projected polygon area in EPSG:5070 is **5,722.2532 km²**. The raster-cell total agrees with that polygon area to the displayed precision; this is a rasterized-area calculation, not a survey of exact boundary fractions.
- All 16 observed class codes are the familiar NLCD-style codes (11, 12, 21–24, 31, 41–43, 52, 71, 81–82, 90, 95). No other code appears inside the King polygon. The CSV and map use the conventional NLCD names for these codes. The largest class is code 42, Evergreen Forest (3,246,886 cells; 1,128.267 sq mi; 51.07% of classified cells).
- The boundary feature's `CENSUSAREA` is **2,115.566 sq mi**, which is **93.808 sq mi (4.43%) less than** the rasterized polygon total. These are not demonstrated to be like-for-like measures: raster area covers the county polygon and its water pixels, while the attribute is a Census land-area figure and may differ in boundary vintage/measurement. For context, class 11 Open Water alone accounts for 76.568 sq mi; removing it does not eliminate the difference. Treat this as a discrepancy requiring a compatible area definition, not proof that either source is wrong.

## Can the published categories and area totals be verified?

**Only partially from the supplied files.** The class codes are all valid familiar NLCD-style codes, and the areas in the CSV are reproducible from the supplied cell counts and 30 m cell size. However, neither input contains a publication citation, explicit class legend, land-cover year, or published per-class area table. Therefore it is not possible to verify that the publisher's category labels, claimed 2024 vintage, or any externally reported class areas agree with these data. The 2024 label in the map follows the requested task; it is not independently established by raster metadata. The CSV should be treated as areas calculated from the supplied raster, not as a transcription of a published table.

## Method

The GeoJSON geometry was assumed to use the standard GeoJSON WGS 84 coordinates and transformed to the raster CRS, EPSG:5070. Pixels whose centers fall inside the polygon were counted; each selected cell was assigned its raster code and area 900 m². The CSV reports the resulting area by class and percent of selected classified cells. This sampling convention and the county area-definition difference should be considered when comparing against another source.
