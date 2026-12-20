# Centre County developed-land reconciliation

## Result and definition

I operationalized **developed** as land-cover codes 21–24 and **land** as valid raster cells excluding code 11 (open water). The source raster has 30 m cells in EPSG:5070 (900 m² per cell); its tags do not identify product/version or observation year. Thus these are code-based, pixel-area estimates, not an independently verified land-cover vintage. The 41 Centre County tracts and county polygon were evaluated separately using pixel-center inclusion (`all_touched=False`); cells were not fractionally allocated at boundaries. Tract percentages use developed pixels / non-water valid pixels; in the final difference row, that field is the tract-minus-county percentage-point difference.

The direct county footprint contains **286,782 developed cells = 258.1038 km² (25,810.38 ha; 63,778.84 acres)**, or **8.9666%** of valid non-water area (2,878.5078 km²). Summing the full tract footprints gives **290,101 cells = 261.0909 km²**, or **9.1040%** of tract land area. For a like-county-footprint comparison, tract cells whose centers fall inside the county polygon sum to 284,929 developed cells (256.4361 km²); that is **1,853 cells / 1.6677 km² below** the direct county result.

## Reconciliation decision

Do not force agreement or prorate totals. The supplied tract union and county polygon are not spatially coincident: their projected vector symmetric difference is **137.207 km²** (74.139 km² county-only; 63.068 km² tract-only). At raster-cell centers, **82,328** county cells have no tract assignment, while **70,079** tract cells fall outside the county polygon; no tract-center overlaps were detected. The county-only cells include 1,853 developed cells, explaining the within-county tract shortfall; the full-tract sum also includes outside-county cells. Boundary/source-vintage provenance is unavailable, so the discrepancy is unresolved, not a land-cover accounting failure.

`tract_reconciliation.csv` has one row per tract and aggregate/reconciliation rows. `analysis.py` reproduces the calculation; `reconciliation_diagnostics.json` records support and class-count diagnostics. Check boundary vintage/provenance before treating the two aggregate estimates as interchangeable.
