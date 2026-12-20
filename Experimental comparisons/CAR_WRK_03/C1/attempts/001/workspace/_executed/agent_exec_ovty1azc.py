import os, csv
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
text='''# Decision note: Centre County simplified land cover

## Classification choices
The supplied `landcover_pa.tif` is a 30 m categorical raster in EPSG:5070. I grouped its source codes into four readable classes: **Developed** (21–24), **Forest** (41–43), **Water** (11), and **Other land** (31, 52, 71, 81, 82, 90, 95). “Other land” deliberately combines remaining mapped categories (including barren, shrub/grass, agriculture, and wetlands); it is not a single ecological cover type. Raster code 0 is treated as NoData, not as a class. The script fails if an unrecognized valid source code appears.

## Spatial and area method
The Centre County feature was selected from `counties.geojson` (state FIPS 42), transformed from its GeoJSON CRS to the raster CRS, and used to crop/mask the raster. Pixel-center inclusion (`all_touched=False`) defines county membership. No resampling or class-code averaging was used. Class area is pixel count × 900 m² (30 m × 30 m in the equal-area raster CRS); percentages use valid county pixels only.

## Result and limits
The mapped valid-cell shares are approximately 72.4% forest, 18.3% other land, 8.9% developed, and 0.4% water. These are raster-derived summaries, not field-verified estimates. The supplied inputs do not document the land-cover product date, accuracy, or detailed source class definitions; small features, mixed pixels, and county-edge cells are subject to the source resolution and masking rule. Interpret the broad classes accordingly.

## Reproduction
Run `python analysis.py` with `AGENT_DATA_DIR` pointing to the read-only inputs and `AGENT_WORKSPACE` to the output folder. The script writes `map.png` and `map_data.csv` alongside itself. The map uses a discrete legend, county outline, north arrow, and 10 km scale bar.
'''
(w/'decision_note.md').write_text(text)
print('note words',len(text.split()))
print('files',[(p.name,p.stat().st_size) for p in sorted(w.iterdir()) if p.name in ['map.png','map_data.csv','decision_note.md','analysis.py']])
with open(w/'map_data.csv') as f:
 rows=list(csv.DictReader(f))
print(rows)
print('percent sum',sum(float(r['percent_of_valid_county_area']) for r in rows),'pixel sum',sum(int(r['pixel_count']) for r in rows))