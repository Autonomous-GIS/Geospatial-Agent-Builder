import os
w=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Washington mapped-road length by county

**Decision.** Treat each row in `roads_wa.gpkg` as an inventory feature (do not deduplicate on geometry or LINEARID), measure its line length geodesically on the WGS84 ellipsoid, and report both the supplied `county_geoid` roll-up and a spatially checked, county-assigned roll-up. Lengths are kilometres. `results.csv` has one row for each of Washington’s 39 counties.

**Independent check.** Each road was intersected with the supplied Washington county polygons; clipped pieces are attributed to the polygon they occupy. Of 374,761 features, 2,983 have positive-length pieces in more than one county. Thus whole-feature source attribution is not a county-boundary allocation. The spatial clipping produces 276,307.083 km within county polygons versus 276,700.639 km in the source roll-up. The 393.556 km residual outside the supplied polygons (0.142% of the inventory) is retained and attributed to each feature’s source county, since the polygons provide no county owner there. After that explicit reconciliation, independent and source totals agree to CSV rounding (3 mm); the output difference column shows the county-level transfers.

**Inventory impact.** County values do change: the spatially reconciled result is 182.373 km higher in Kittitas (+2.20%) and 175.656 km lower in King (-0.72%); Thurston is 139.434 km lower (-2.43%). Publish `independent_reconciled_km` when county geography is the intended definition, and retain `reported_length_km` for audit/comparison. The outside-polygon remainder should be flagged, not silently discarded. The inputs do not establish why those line portions fall outside the supplied boundaries. Repeated exact geometries exist, but identical geometry alone is insufficient evidence of erroneous duplication; totals therefore count mapped feature records, not unique physical centerline mileage.

`analysis.py` performs the aggregation; `test_analysis.py` tests boundary splitting, reconciliation, and invalid county references. The full 39-county run was also executed on the supplied files.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()))