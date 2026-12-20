import os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: King County tract developed-land share

**Recommendation:** Use `center_share` (pixel-center inclusion) for comparative tract reporting; retain `all_touched_share` as a boundary-sensitivity column, not as a co-equal estimate. Both are valid-cell proportions at the supplied raster’s 30 m resolution, not fractional-area calculations. Center sampling gives each pixel to at most one non-overlapping tract under ordinary boundaries. All-touched includes every cell touched by a tract edge, expanding the sampled footprint and potentially counting the same edge cell in multiple adjacent tracts; its share can move either way depending on the land-cover classes added.

**Observed sensitivity:** For 495 King County tracts, unweighted tract-average share is 82.88% under center inclusion and 82.99% under all-touched (mean change +0.11 percentage points). The methods produce different shares for 343 tracts; the largest absolute tract difference is 3.33 points. The 124 smallest tracts by projected area (≤1.290 km²) have a median 10.2% more valid cells under all-touched, despite only 20 having a changed share. Small or narrow/irregular zones therefore have higher relative boundary-cell exposure; cell-count growth does not necessarily change a share if added cells have similar classes. These comparisons are sensitivity diagnostics, not evidence that either rule is exact area.

**Definitions and limits:** Developed is assumed to be codes 21–24 (NLCD-style coding); NoData (0) is excluded from numerator and denominator. The supplied raster has no product, legend, or vintage metadata, so class interpretation and temporal relevance remain unverified. `results.csv` shares are proportions (0–1); differences are percentage points. Tract means above weight every tract equally, not by land area. A 30 m grid limits detail; fractional cell coverage would be preferable for an areal estimate but was not computed.

Run `python analysis.py` from the workspace environment; run tests with `pytest -q test_analysis.py`.
'''
(ws/'decision_note.md').write_text(note)
# update inspectable work record
state_path=ws/'skill_task_state.json'; st=json.loads(state_path.read_text())
st['verified_evidence']=[
 {'observation':'Land-cover raster is EPSG:5070, 30 m, uint8, NoData=0; categories observed in King County footprint include 21-24 and standard categorical codes 11-95. No raster legend/product/vintage tags were present.','source':'AGENT_DATA_DIR/landcover_wa.tif metadata and King-footprint value scan'},
 {'observation':'495 King County tracts identified by STATEFP=53 and COUNTYFP=033; tract input EPSG:4326, geometries valid; transformed to raster CRS.','source':'AGENT_DATA_DIR/tracts_wa.gpkg layer tracts'}]
st['completed_operations']=['Implemented per-geometry windowed zonal counting with center and all-touched masks; NoData excluded and categorical raster never resampled.','Generated results.csv with valid/developed counts, shares, percentage-point deltas, and cell-count differences for all 495 tracts.','Ran analysis.py successfully and pytest synthetic tests (2 passed); synthetic cases test NoData exclusion, boundary-cell expansion, and a sliver with no center sample.','Validated all shares in [0,1], no zero-support King tract, developed counts do not exceed valid counts, and 343/495 shares differ between methods.']
st['verified_artifact_paths']=['analysis.py','test_analysis.py','results.csv','decision_note.md']
st['validation_gates']={'NoData excluded, no categorical resampling':'passed','center and all-touched compared':'passed','synthetic boundary inclusion test':'passed','per-zone count and share invariants':'passed; all 495 zones have valid support and shares [0,1]'}
st['next_action']='Deliver artifacts; note class-product interpretation is conditional because source raster metadata lacks product, legend, and vintage.'
state_path.write_text(json.dumps(st,indent=2))
print('word count',len(note.split()),'artifacts',[(x,(ws/x).stat().st_size) for x in ['results.csv','decision_note.md','analysis.py','test_analysis.py']])