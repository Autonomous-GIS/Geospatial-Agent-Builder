import os
note='''# King County roads extract — review decision

**Decision: conditionally usable for mapped line-length summaries after spatial clipping and duplicate sensitivity review; not trustworthy as supplied for unqualified county totals or network/connectivity statistics.**

The input is a statewide EPSG:4326 line layer (374,761 records); King County was selected using the supplied GEOID 53033 polygon. The King-coded subset has 66,653 valid, non-empty LineStrings and 66,653 distinct `LINEARID`s. However, exact direction-insensitive source-geometry matching finds 416 repeated-geometry groups (846 records). Records are segmented features (King-coded clipped length median about 163 m); feature endpoints are not a validated graph.

**Boundary behavior is material.** King-coded records total 24,385.9 km before clipping, but 276.3 km of that geometry lies outside the supplied King polygon: 515 records have no line length inside and 334 more cross the boundary. Conversely, 314 line records attributed to other counties contribute 85.1 km inside the King polygon. The reviewed layer therefore includes every source record with positive line length in the polygon, retains its source `county_geoid`, and flags county-code agreement; it does not trust the county code as a spatial clip.

`roads_reviewed.gpkg` contains 66,452 clipped source records, measured in EPSG:32610 and stored as EPSG:4326. Gross mapped length is 24,194.6 km. Exact coincident clipped geometry occurs in 446 groups (918 records), accounting for 284.9 km beyond one record per exact geometry (1.18% of gross); 23,909.8 km is an exact-geometry deduplication sensitivity, **not** an asserted corrected total. Duplicates are flagged, not dropped, because coincident records may carry distinct source attributes. All road classes are retained; apply a documented MTFCC/RTTYP scope for a class-specific “road” total.

Do not infer traversable links or report connected components from this inventory. Exact endpoint-coordinate coincidences (and endpoint-degree counts in `audit.csv`) are diagnostics only; they do not establish junctions, and clipping creates artificial boundary endpoints. Connectivity work requires explicit noding, duplicate/overlap policy, grade/access controls, and validation. `audit.csv` records metric definitions; `analysis.py` rebuilds the files from the read-only inputs.
'''
print('word count',len(note.split()))
open(os.path.join(os.environ['AGENT_WORKSPACE'],'decision_note.md'),'w').write(note)
