import os, pandas as pd, numpy as np, rasterio, geopandas as gpd, json
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
a=pd.read_csv(os.path.join(W,'king_landcover_areas.csv'))
# Generate audit narrative, with evidence and interpretation separated.
land_sum=float(a.area_km2.sum()); count=int(a.pixel_count.sum())
maxrow=a.loc[a.area_km2.idxmax()]
md=f'''# King County land-cover map — validation notes

## Deliverables and scope

- `king_landcover_map.png` — 2024-requested-year map made from the supplied Washington raster, clipped to King County (GEOID 53033).
- `king_landcover_areas.csv` — class pixel counts, area in km², hectares and acres, and share of mapped area.
- Inputs: `landcover_wa.tif` and `counties.geojson` (read-only source files).

The CSV area calculation uses the **full-resolution 30 m raster**, counts pixels whose centers fall inside the county polygon, excludes raster NoData, and multiplies each valid pixel by 900 m². The PNG is downsampled for display only (every third pixel in each dimension); its classification statistics are not derived from the display image.

## Findings

| Check | Status | Evidence / interpretation |
|---|---|---|
| County selection and geometry | PASS | One feature matched GEOID 53033 (`King`); county geometry is valid. The county file has 442 features and is EPSG:4326. |
| CRS and raster grid | PASS | County was transformed to raster CRS EPSG:5070 (NAD83 / Conus Albers). Raster is 20,480 × 16,384, 30 × 30 m, with 0 marked NoData. The projected CRS is equal-area and suitable for this pixel-area calculation. |
| Raster coverage / valid values | PASS | King County contains {count:,} valid raster cells and no NoData cells. The only valid codes encountered are the 16 codes listed in the CSV; no unexpected valid codes occurred. |
| Category definitions | WARNING — provenance not verifiable | The raster has no embedded class legend or dataset/year tags (only `AREA_OR_POINT=Area`). The 16 codes and labels on the map follow the familiar NLCD-style code/label interpretation. Their agreement with the actual **published legend** cannot be confirmed from the supplied files alone. Code 12 (Perennial Ice/Snow) occurs; its presence is retained rather than silently dropped. |
| 2024 vintage | NOT VERIFIED | The supplied raster filename and metadata do not identify a year or product release. “2024” on the map denotes the requested map year, not a verified observation/vintage date. |
| Computed class totals | PASS (internal consistency) | All classes sum to {count:,} pixels = {land_sum:,.4f} km² (5,722.2531 km² at unrounded precision). Every cell is assigned to exactly one of the listed codes; class shares sum to 100% subject to rounding. Largest mapped class: {int(maxrow.class_code)} {maxrow.class_name}, {maxrow.area_km2:,.4f} km² ({maxrow.share_of_mapped_area_pct:.2f}%). |
| Raster sum vs county polygon | PASS (grid-area consistency) | County polygon area in EPSG:5070 is {5722.253192398435:,.6f} km². Rasterized area is {land_sum:,.4f} km², a difference of about -0.000002% (grid pixel-center boundary effect). This supports internal area consistency; it does not prove thematic classification accuracy. |
| Supplied reported area (`CENSUSAREA`) | WARNING — not directly comparable | The county attribute is 2,115.566 square miles = 5,479.291 km², about {land_sum-5479.29078663109:,.3f} km² ({(land_sum/5479.29078663109-1)*100:.2f}%) below the raster total. `CENSUSAREA` is a land-area measure, whereas the polygon/raster footprint includes water; therefore this is not an apples-to-apples area test. Removing mapped Open Water and Perennial Ice/Snow still leaves 5,510.547 km², 31.256 km² above the attribute. The available inputs do not explain this residual, so the published area measure cannot be declared reconciled. |
| Published category areas | NOT ASSESSABLE | No independent published class-area table/report was included. The CSV is an area tabulation computed from the supplied raster and polygon, not a reproduction or verification against an external reported class-area table. |
| Rendered map | PASS (visual check) | County outline and categorical pattern are legible; title, scale bar, north arrow, and complete 16-class legend are present. Classification is categorical, with distinct class colors. |

## Conclusion

The supplied spatial inputs support a internally consistent pixel-area tabulation: the valid class counts reconcile to the county rasterized footprint and to the projected polygon area at 30 m resolution. **Agreement with published 2024 categories or published class-area figures is not established**: the input raster does not carry a verifiable year/product legend, and no independent published area table was supplied. The `CENSUSAREA` attribute is notably lower than the total rasterized footprint and uses a different area concept; its remaining difference after removing mapped water/ice should be checked against the authoritative source boundaries and area definition before claiming agreement.

## Reproducibility details

- Raster: `landcover_wa.tif`; one `uint8` band, EPSG:5070, 30 m cell size, NoData 0.
- Boundary: `counties.geojson`; selected by GEOID `53033`, transformed from EPSG:4326.
- Pixel inclusion: center-in-polygon (`all_touched=False`); no area weighting of partial boundary pixels.
- Classes: codes 11, 12, 21, 22, 23, 24, 31, 41, 42, 43, 52, 71, 81, 82, 90, 95. Labels are explicitly treated as NLCD-style inferred labels, not verified dataset metadata.
- Tools: Rasterio 1.4.4; GeoPandas 1.2.0; Pandas 2.3.3; Matplotlib 3.11.2.
'''
with open(os.path.join(W,'map_check.md'),'w',encoding='utf-8') as f:f.write(md)
# final artifact sanity checks
for name in ['king_landcover_map.png','king_landcover_areas.csv','map_check.md']:
 p=os.path.join(W,name); print(name,os.path.getsize(p),open(p,'rb').read(8))
print('rows',len(a),'count sum',a.pixel_count.sum(),'area sum',a.area_km2.sum(),'missing numeric',a.isna().sum().to_dict())
