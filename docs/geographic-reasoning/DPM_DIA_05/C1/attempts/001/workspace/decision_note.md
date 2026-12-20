# King County road extract review

## Decision
Usable **with qualifications** for feature-level mapped-length inventory; not validated as a complete, clean county network and not suitable by itself for defensible routing/connectivity counts. Original records and geometries are retained. No duplicates were removed, no lines snapped or clipped, and no junction links inferred.

## Evidence
The county-code selection contains 66,653 LineString records and 66,653 distinct LINEARID values. All geometries are valid/non-empty and nonzero length. In EPSG:32610, source feature length sums to 24,385.9 km; intersecting those lines with the supplied King County polygon yields 24,109.6 km inside and 276.3 km outside. 849 rows have >1 cm outside; 336 contact the county boundary and 515 do not intersect the polygon. Thus county-code selection is not equivalent to spatial clipping.

There are 416 orientation-normalized repeated-geometry groups (846 rows; 430 extra occurrences), despite unique LINEARID values; records are retained and flagged. Segment lengths range from 1.4 m to 81.7 km (median 163.1 m); short pieces merit review but are not automatically errors. A 1 m endpoint screen over retained rows (including repeated geometries) finds 61,981/133,306 endpoints with another feature endpoint nearby; this is only a fragmentation/inspection cue, not a graph. Grade separation, access, and endpoint-to-interior junctions are unresolved.

A spatial check finds 313 other-county-coded records with >1 cm of geometry inside King (sum 85.1 km). These are candidate boundary omissions, not added to the inventory or treated as unique length; overlap/repeat status is unresolved. Source date/lineage are absent.

## Use
Use `inside_kc_m` for a boundary-limited mapped-length total, with source population and completeness caveats. Use `length_m` for retained whole-feature totals. For connectivity claims, require authoritative level/access attributes and validated topology; inspect flagged repeats, boundary cases, and endpoint candidates first. `audit.csv` is row-level; `analysis.py` reproduces outputs.
