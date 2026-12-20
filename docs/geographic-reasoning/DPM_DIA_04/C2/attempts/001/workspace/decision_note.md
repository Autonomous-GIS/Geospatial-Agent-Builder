# LINEARID audit — Centre County, Pennsylvania

## Decision
**Scoped record-key result: pass, with an important feature-identity warning.** The supplied roads layer contains 8,152 records whose LineStrings intersect Centre County (county polygon GEOID 42027). LINEARID is populated and unique on all 8,152 records (8,152 distinct values; null/blank: 0/0; repeated IDs in scope: 0 records). Thus it is a defensible key for the observed Centre-intersection records in this file. This does not independently validate the authoritative meaning, release stability, or real-world road identity of LINEARID: no identifier specification or source vintage was supplied.

## Conflicts and cautions
The target subset has **492 exact-geometry groups (994 records)** with multiple distinct LINEARIDs (group sizes: 2 records: 482 groups, 3 records: 10 groups). These are candidate co-located or duplicate representations, not proven errors: geometry equality cannot establish whether road/route records are the same real feature. Review before treating each LINEARID as a separate physical road asset. The conflict register includes every affected record.

Across the complete input, **536 LINEARIDs occur in 1072 rows**. All 536 repeated-ID groups have identical WKB geometry; the repeated records differ by county_geoid (county partitions), and the composite (LINEARID, county_geoid) has 0 duplicate groups. None of these repeated-ID rows intersects Centre County. The register includes these statewide repeats as a scope/key caveat; they do not reduce within-Centre LINEARID uniqueness.

## Recommendation and limits
For a **distinct-feature inventory of the Centre-intersecting source records**, use `LINEARID` as the feature key and retain `county_geoid`, source release/vintage, and source-row provenance as attributes. Investigate the coincident-geometry groups before interpreting them as distinct physical assets. If storing every county-partitioned source row from the full file, use `(LINEARID, county_geoid)` as a row key in this observed extract, then deduplicate repeated LINEARIDs when building a feature inventory; that composite is not a substitute feature identity. No code-list/domain, temporal stability, or authoritative semantic check was possible. Intersections used equal input CRS EPSG:4326; Centre polygon was valid. Exact WKB equality was used for coincidence checks.
