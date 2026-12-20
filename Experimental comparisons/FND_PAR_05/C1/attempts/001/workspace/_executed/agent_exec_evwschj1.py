import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# King County developed land on steep terrain — decision note

**Estimate (conditional on the supplied rasters):** Developed land is classes 21–24 (developed open space through high-intensity developed). Of 1,594,792 developed 30 m cells (about 1,435.31 km²), **68,541 cells / 61.69 km² (4.30%)** have slope **≥15°**. At the stricter **≥30°** threshold, **7,689 cells / 6.92 km² (0.48%)** qualify. Both percentages use the same developed-cell denominator. Raising the cutoff reduces the share by 3.82 percentage points; the ≥30° land is about 11.2% of the ≥15° result.

**Interpretation:** A 15° cutoff captures a modest but discernible share of mapped developed cover on inclined terrain. A 30° cutoff identifies a much smaller, unusually steep subset—less than one-half of one percent. These are countywide area shares, not counts of buildings or parcels, and do not identify where within the county those cells occur. Area is horizontal map area, not slope-corrected surface area.

**Method and coverage:** I aligned the continuous elevation surface to the 30 m, EPSG:5070 land-cover grid by bilinear resampling, calculated Horn 3×3 slope with 30 m horizontal spacing, and included only land-cover cells whose centers fall inside King County. Developed classes were treated categorically (not interpolated). The county mask contains 6,358,059 cells; all have valid land cover and valid 3×3 terrain support (100% coverage for each). All 1,594,792 developed cells are in that usable overlap, so no developed-cover extrapolation for missing terrain was needed. Thresholds use a common denominator.

**Caveats:** The inputs have no descriptive product/date metadata; class meanings are inferred from their familiar coded scheme. Elevation has no declared vertical units; values (approximately −1.5 to 2,420 after resampling) are interpreted as meters. If that assumption is wrong, the slopes and estimates change. Resampling, 30 m resolution, cell-center boundary inclusion, and the slope algorithm also affect borderline cells. Treat results as raster-based estimates, not parcel-level measurements.

See `results.csv` for counts, areas and coverage; `analysis.py` reproduces the calculation. `diagnostics.json` records validation summaries.
'''
(w/'decision_note.md').write_text(note)
state_path=w/'skill_task_state.json'; state=json.loads(state_path.read_text())
state['completed_operations']=['Inspected raster metadata and county feature; verified county GEOID 53033 and land-cover class histogram.','Warped elevation to the 30m EPSG:5070 land-cover crop; computed Horn 3x3 slope and county/developed masks.','Calculated ≥15° and ≥30° shares on the same valid developed-cell population; wrote and reran analysis script.','Validated monotonic counts (68,541 >=15°; 7,689 >=30°), identical denominator (1,594,792), and 100% land-cover and terrain coverage in county mask.']
state['artifacts']=['results.csv','decision_note.md','analysis.py','diagnostics.json']
state['unresolved_assumptions']=['Elevation vertical units are not declared; values are plausible for meters, assumed meters for slope computation.','County boundary rasterized by cell-center inclusion.','Classification semantics are inferred from familiar 21–24 developed classes; product/date metadata unavailable.','Terrain slope is a 30m-grid estimate from bilinearly resampled elevation.']
state['validation_gates']=['CRS/resolution/NoData/category values inspected.','Same usable developed-cell denominator used at both cutoffs.','County land-cover, terrain and developed-terrain coverage reported as 100%.','Threshold counts are monotone and checked; 15° and 30° estimates reported separately.']
state['status']='completed; conditional on assumed meter elevation units and class semantics'
state_path.write_text(json.dumps(state,indent=2))
print('note words',len(note.split()))
