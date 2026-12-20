import os
ws=os.environ['AGENT_WORKSPACE']
text='''# King County roads — review notes

## Deliverables and scope

- `king_roads_reviewed.gpkg` — analysis-ready line layer `king_roads_reviewed` (66,653 features), projected to **EPSG:2926 (NAD83 / Washington North, US survey feet)**. `length_m` is planar geometry length converted to metres.
- `road_attribute_audit.csv` — one row per exported feature, keyed by `linearid`, with source attributes, length, QA indicators, outside-boundary fraction/distance, and concatenated `audit_flags`.

The input was the supplied `roads_wa.gpkg` / `roads` layer (EPSG:4326; 374,761 Washington features) and `counties.geojson`. King County was selected by the source attribute `county_geoid == '53033'`; selected rows also all say `state_code == 'WA'`. The supplied King County polygon (GEOID 53033) was used only for a spatial QA comparison. **Features were not clipped or removed based on that polygon.** Source attributes were not imputed, recoded, or silently corrected. The output keeps all King-tagged rows, including paths and other ancillary feature classes, so the intended inventory scope can be chosen downstream.

## Reliability assessment

**Overall: usable with material caveats (moderate reliability for a preliminary coverage inventory; not sufficient by itself as a verified or complete road inventory).**

### Strengths / checks passed

- All 66,653 selected records have a non-null, unique `LINEARID`; all have a non-null `MTFCC`, state code, and county GEOID. The selected county and state tags are internally consistent.
- The selected geometries are non-empty, valid LineStrings. The output round-tripped with all 66,653 features and audit rows.
- Thirteen observed MTFCC values map to recognized road/path feature classes (see `mtfcc_label`). Codes have been retained unchanged. Most features are `S1400` (local/neighborhood roads or streets): 62,881 (94.3%).
- `RTTYP` has seven observed values (`M`, `O`, `S`, `I`, `C`, `U`, plus null); no unrecognized values were found in the supplied King-tagged subset. The original codes are retained rather than interpreted as a complete access/ownership classification.

### Issues requiring attention

1. **Substantial missing name/type data.** `FULLNAME` and `RTTYP` are both null on exactly 23,609 records (35.4%); all observed nulls are paired. This appears systematic rather than isolated, but the inputs provide no explanation. Nulls remain null; do not treat missing names as unnamed-road proof or impute a road type. Missingness is particularly prevalent among non-`S1400` classes (for example all 1,294 `S1630` ramp records and all 162 `S1750` internal park road records have null names/type).
2. **County attribute versus polygon mismatch.** Using the supplied county polygon and projected lengths, 809 records have more than 1% of their line length outside the polygon; 515 do not intersect it at all, and 406 are more than 100 m from it. The maximum line-to-polygon distance is about 5.07 km. This is a meaningful scope/location QA concern. It could reflect boundary/version or attribution differences, but the supplied inputs do not establish the cause. It is not safe to discard or clip these records automatically. Review the flagged records against authoritative current county limits/source documentation before a strict geographic inventory.
3. **Exact duplicate geometries.** 840 records occur in 413 groups with byte-identical source geometries (427 records beyond one per group). Their `LINEARID`s are nevertheless unique. These may be duplicate representations or legitimately coincident features; they were retained and flagged, not deduplicated. Review before summing lengths or treating rows as unique physical road segments.
4. **Inventory scope.** `MTFCC` includes ramps, private roads, parking-lot/internal park roads, vehicular trails, walkways, stairways, alleys, and bike paths in addition to conventional streets. Filter or separately report classes according to the inventory definition; do not equate every line with a public, motor-vehicle road. These source fields alone do not establish public access, ownership, operational status, or completeness.
5. **Unknown currency/provenance.** No source vintage or attribute documentation accompanied the supplied files. No independent contemporary road dataset was available for completeness or positional validation. Treat the output as a reviewed derivative of the supplied snapshot, not a statement of current conditions.

## Output fields and audit interpretation

The GPKG preserves source attributes as lowercase `linearid`, `fullname`, `rttyp`, `mtfcc`, `state_code`, and `county_geoid`; adds a readable `mtfcc_label`, `length_m`, and QA fields. `outside_county_frac` is the estimated fraction of each projected line length outside the supplied King polygon; `outside_county_gt1pct` uses a review threshold of **greater than 1%**. `duplicate_geometry` identifies exact WKB geometry repeats. `audit_flags` combines the relevant conditions (`missing_fullname`, `missing_rttyp`, `duplicate_geometry_review`, `geometry_outside_county_gt1pct`, `unmapped_mtfcc`; `none` means no implemented flag was triggered). The CSV additionally reports `distance_to_county_boundary_m`.

Lengths are planar in EPSG:2926, converted from US survey feet to metres; they are useful for local analysis but are not geodesic lengths. The sum across all retained features is approximately 24,394 km and should **not** be reported as unique public-road mileage without resolving duplicate/coincident lines and filtering to a defined network scope.

## Recommended next steps

1. Confirm the intended road inventory scope (public motor-vehicle network versus all transportation/driveway/path features) and filter by MTFCC accordingly.
2. Investigate the 809 spatially flagged county mismatches, prioritizing the 515 non-intersecting records and those farthest from the boundary. Confirm source vintage and whether county tags or polygon are authoritative.
3. Review the 413 coincident-geometry groups; only deduplicate when independent evidence supports it.
4. Obtain attribute definitions/source vintage and, if completeness or current coverage is important, validate against an authoritative current local/state road inventory. Preserve missing values until supported updates are available.
'''
with open(ws+'/review_notes.md','w',encoding='utf-8') as f:f.write(text)
print('wrote',os.path.getsize(ws+'/review_notes.md'))