import os
w=os.environ['AGENT_WORKSPACE']
note='''# Developed-land share: King County census tracts

## Decision
Use `center_share` (and its percent version) for comparative reporting. It assigns each 30 m raster cell by its center, so a cell is not counted in multiple adjacent tracts. Keep `all_touched_share` as a sensitivity check, not as the headline comparison: `all_touched=True` includes every cell intersected by a polygon and duplicates boundary cells across tracts. It can also change estimates in either direction depending on the land-cover classes along the boundary. A very small/sliver polygon can have no cell centers; that estimate is undefined (NaN), not zero. The all-touched estimate can be useful for capturing that footprint but is particularly sensitive to boundary geometry.

## Method and observed sensitivity
`analysis.py` projects tract polygons to the raster CRS, selects King County (Washington FIPS 53033), and computes developed valid cells / all valid selected cells for each rule. Developed classes are 21–24 (NLCD-style developed intensity classes); raster NoData is excluded from numerator and denominator. The inputs are a 30 m EPSG:5070 categorical raster and Washington census-tract GeoPackage (tracts in EPSG:4326). The raster covers the selected tract extents. Its metadata does not identify a land-cover product/year, so the class interpretation is an explicit assumption; verify against the data provider before substantive publication.

For these inputs, 495 tracts had center estimates. All-touched included a median 163 additional cells per tract. In the smallest land-area quartile, those extra cells were a median 10.2% of center-included cells, versus 3.6% in the largest quartile. Across all tracts, median absolute share difference was 0.16 percentage points (90th percentile 0.80 pp); the largest absolute difference was 3.33 pp (tract 53033006701: 97.24% center vs 93.90% all-touched). Thus boundary choice affects pixel support more consistently than it changes shares, but can affect small/complex tracts materially. Shares are cell-count estimates, not fractional-area overlay estimates.

Run `python analysis.py` to create `results.csv`; override inputs with `--tracts`, `--raster`, and `--output`. Tests: `pytest -q test_analysis.py`.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()))
import pandas as pd
p=os.path.join(w,'results.csv');d=pd.read_csv(p)
print('rows/cols',d.shape,'head',d.head(2).to_string(index=False),'last',d.tail(1).GEOID.tolist())
print('outputs',[(x,os.path.getsize(os.path.join(w,x))) for x in ['analysis.py','test_analysis.py','decision_note.md','results.csv']])