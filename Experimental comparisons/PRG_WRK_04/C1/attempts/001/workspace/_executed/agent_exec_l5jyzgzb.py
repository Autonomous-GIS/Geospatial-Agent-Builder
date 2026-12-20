import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: county land-cover summaries

## Result and interpretation

The summaries show a strong contrast: Centre County is predominantly forest (72.39% across classes 41–43), led by deciduous forest (1,838,439 pixels; 57.25%). Allegheny County has a larger developed share (56.79% across classes 21–24); its largest single class is deciduous forest (732,171; 33.65%), followed by developed open space (20.81%) and low-intensity development (19.22%). These are pixel-based summaries, not population or land-area estimates adjusted for mixed pixels.

## Method and scope

`analysis.py` selects Pennsylvania county GEOIDs 42003 (Allegheny) and 42027 (Centre), reprojects each county polygon to the raster CRS, and processes only the county bounding windows in 512-pixel tiles. A pixel is assigned to a county when its center falls within the polygon (`all_touched=False`). Counts include valid raster cells; raster NoData (0) is excluded. Each class share is its count divided by the total valid cells counted for that county. The 30 m grid is in EPSG:5070; counts can be converted to nominal grid area using 900 m² per cell, but that should not be interpreted as surveyed acreage.

Class names use the conventional NLCD code legend. The supplied raster has no year/source legend metadata, so its product vintage and provenance cannot be independently established from these inputs; do not infer a specific NLCD year. The summaries describe only valid cells represented by the supplied raster.

## Reproduction

With `rasterio`, `geopandas`, and `numpy` installed, run:

```bash
python analysis.py --data-dir "$AGENT_DATA_DIR" --output-dir "$AGENT_WORKSPACE"
```

The script reads source inputs without modifying them and writes `results.csv`. It calculates in bounded windows rather than loading the raster into memory.
'''
open(os.path.join(ws,'decision_note.md'),'w',encoding='utf-8').write(note)
print('word_count',len(note.split()))