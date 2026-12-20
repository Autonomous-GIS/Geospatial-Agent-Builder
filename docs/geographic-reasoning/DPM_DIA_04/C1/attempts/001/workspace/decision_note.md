# LINEARID assessment — Centre County, Pennsylvania

## Decision
Within the 8,152 road records whose geometries intersect Centre County (GEOID 42027), LINEARID is unique for source records in this snapshot: 8,152 distinct, nonblank IDs and 0 duplicate-ID records. It is a suitable record-level key for this supplied snapshot, but not proven stable across releases; for a longitudinal inventory use `(source dataset, source vintage, LINEARID)` and retain the source vintage.

## Conflicting / review-worthy records
Exact WKB comparison found 492 groups (994 records) with coincident geometry but different LINEARIDs; all 492 groups have differing FULLNAME values, and 56 groups also differ in RTTYP. Examples: 1103676514921 (T873) / 1103676514940 (E Duncan St); 1103860021191 (W Vine St) / 1103860022666 (Vine St). These are not duplicate LINEARIDs: they may represent aliases, overlapping road classifications, or source conflation and should be reviewed rather than automatically collapsed. 222 intersecting records carry a county_geoid other than Centre (likely cross-county/primary-county attribution, not by itself an error); 2,055 have no FULLNAME.

## Recommendation and limits
Use LINEARID as the inventory key for distinct source records, with the dataset/vintage namespace for persistence. If the inventory instead means unique physical centerline geometry, LINEARID alone does not deduplicate coincident records: adjudicate the geometry groups, names, and route types and document a merge policy. results.csv includes every intersecting record and flags all findings; `geometry_group` is a SHA-256 prefix of exact geometry WKB, not a fuzzy or topological equivalence key. Assessment is limited to the supplied files and snapshot; no identifier specification or release metadata was supplied, so cross-vintage stability and authoritative semantics are not verified.
