import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note — Pima County OPEN hospital facilities

Created `validated_facilities.gpkg` (layer `facilities`) with 21 records selected from `hospitals.csv` where state is AZ, county is Pima, county FIPS is 4019, and status is OPEN. Point coordinates were interpreted as longitude/latitude in EPSG:4326 and projected to EPSG:26912 (NAD83 / UTM zone 12N, metres). Original CSV attributes—including the source latitude and longitude—were retained; no repair or source-data edits were made.

**Preservation decision:** The output faithfully preserves the 21 selected facility rows and their attribute values by `hospital_id`. The output was reopened and checked: count, required fields/values, Point geometry, CRS, projected coordinates (inverse-transform maximum discrepancy approximately 1.42e-14 degrees), and reprojection consistency passed. See `validation.csv` for reproducible checks and per-record results; rerun `analysis.py` to regenerate the layer and report.

**Important exception:** Record `hospital_id=7885739` is marked OPEN and Pima County in the supplied table, and its source coordinates are faithfully retained, but the point falls outside the supplied Pima County boundary (Census GEOID 04019) by about 605.6 m. It remains in the output to avoid silently dropping or altering a supplied matching record. Therefore the layer faithfully represents the *records as supplied*, but does not pass a strict spatial county-membership check for every point. Review this record with the data steward before relying on county-boundary inclusion.

The projected CRS assumes the source latitude/longitude values use WGS84; the county boundary is read in its declared geographic CRS and transformed to the same target CRS for the containment check. Geometry validity and attribute/coordinate preservation are integrity checks, not proof of real-world positional accuracy.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
print(len(note.split()))