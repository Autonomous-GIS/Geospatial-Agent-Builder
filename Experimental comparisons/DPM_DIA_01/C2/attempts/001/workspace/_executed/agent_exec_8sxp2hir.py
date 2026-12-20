import os,pathlib,json,hashlib,datetime
import geopandas as gpd,pandas as pd,numpy as np
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
gpkg=ws/'king_roads_reviewed.gpkg'; csvp=ws/'road_attribute_audit.csv'
# Correct descriptive MTFCC labels and preserve full source attributes
out=gpd.read_file(gpkg,layer='king_roads_reviewed')
labels={'S1100':'Primary road','S1200':'Secondary road','S1400':'Local/neighborhood/rural road or city street','S1500':'Vehicular trail','S1630':'Ramp','S1640':'Service drive','S1710':'Walkway/pedestrian trail','S1720':'Stairway','S1730':'Alley','S1740':'Private road','S1750':'Internal park road','S1780':'Parking-lot road','S1820':'Bicycle path/trail'}
out['mtfcc_label']=out.MTFCC.map(labels).fillna('Unmapped/unknown MTFCC')
out.to_file(gpkg,layer='king_roads_reviewed',driver='GPKG',index=False)
# Curate audit distribution detail: do not explode IDs/names into high-cardinality value listings
au=pd.read_csv(csvp,low_memory=False)
keep=au[~((au.check=='value_distribution') & (au.field=='LINEARID'))].copy()
name=keep[(keep.check=='value_distribution')&(keep.field=='FULLNAME')].copy()
name=name[~name.value.astype(str).isin(['[NULL/BLANK]','nan'])]
name['count_num']=pd.to_numeric(name['count'],errors='coerce')
top=name.sort_values(['count_num','value'],ascending=[False,True]).head(25)
other=name.loc[~name.index.isin(top.index)]
keep=keep[~((keep.check=='value_distribution')&(keep.field=='FULLNAME'))]
keep=pd.concat([keep,top.drop(columns='count_num')],ignore_index=True)
if len(other):
 count=int(pd.to_numeric(other['count'],errors='coerce').sum())
 distinct=len(other)
 keep=pd.concat([keep,pd.DataFrame([{'scope':'King County source records','field':'FULLNAME','check':'value_distribution','value':'[OTHER NON-NULL NAMES AGGREGATED]','count':count,'denominator':66653,'percent':round(count/66653*100,4),'status':'descriptive; not a domain check','example_source_fids':'','notes':f'Aggregates {distinct} other distinct non-null name values; top 25 frequencies shown separately.'}])],ignore_index=True)
keep.to_csv(csvp,index=False)
# Re-open for validation
check=gpd.read_file(gpkg,layer='king_roads_reviewed')
assert len(check)==66138 and check.crs.to_epsg()==32610
assert check.geom_type.isin(['LineString','MultiLineString']).all()
assert check.LINEARID.is_unique
assert check.geometry.is_valid.all() and (~check.geometry.is_empty).all()
assert np.isclose(check.geometry.length.sum(),check.clip_length_m.sum(),atol=.001)
assert check.mtfcc_label.notna().all()
classes=check.groupby(['MTFCC','mtfcc_label','vehicle_candidate']).size().reset_index(name='features')
veh_km=float(check.loc[check.vehicle_candidate].geometry.length.sum()/1000)
nonveh_km=float(check.loc[~check.vehicle_candidate].geometry.length.sum()/1000)
# Checksums of immutable source inputs
checks={}
for fname in ['roads_wa.gpkg','counties.geojson']:
 h=hashlib.sha256()
 with open(root/fname,'rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
 checks[fname]=h.hexdigest()
notes=f'''# King County roads: attribute review and analysis-ready preparation

## Decision summary

The supplied road layer is **usable as a descriptive, county-bounded coverage inventory with cautions**, but the attributes do not establish a verified inventory of every real-world road, its current name, public status, or routability. Structural consistency is better supported than thematic correctness or completeness. Use the `vehicle_candidate` field as a transparent first-pass filter only; do not interpret it as a verified public/drivable-road flag.

No independent road reference, source date/version, attribute dictionary, or completeness specification was supplied. Accordingly, this review does **not** measure absolute completeness, positional accuracy, currency, or the truth of road names/classes. The county polygon is used only to select/clip a county extent, not as a road truth source. No geometry was snapped, deduplicated, or repaired.

## Inputs and scope

- `roads_wa.gpkg`, layer `roads`: {374761:,} Washington line features, source CRS EPSG:4326, fields `LINEARID`, `FULLNAME`, `RTTYP`, `MTFCC`, `state_code`, `county_geoid`; no data date or schema version was available in the supplied files.
- `counties.geojson`: supplied county reference; selected King County by GEOID `53033` / name `King`, then projected with the roads for processing.
- King selection initially used the source `county_geoid == '53033'`: **66,653** records. `LINEARID` was unique on this selection (66,653/66,653), `state_code` was `WA` throughout, and `county_geoid` was `53033` throughout.
- Analysis CRS/output CRS: **EPSG:32610 (WGS 84 / UTM zone 10N; metres)**, a local projected CRS suitable for county-scale length/clipping. Source coordinates were transformed, not relabelled. County polygon and road geometries were both reprojected before planar clipping/length calculation.
- The boundary-clipped output retains all source MTFCC classes (not just vehicle candidates), uses source tags unchanged, and is not a repaired network.

## Attribute reliability findings

| Field / check | Observed result | Interpretation for inventory |
|---|---:|---|
| `LINEARID` | No null/blank values; unique for all 66,653 county-tagged records | Good within this selected source extract as a record key; does not prove cross-version stability or road-level uniqueness. |
| `FULLNAME` | 23,609/66,653 null or blank (**35.42%**) in county-tagged input; 23,177/66,138 (**35.04%**) in clipped output | A substantial limitation for name-based inventory/search; missing name is not evidence a road is absent or nameless in reality. Completeness of names among non-null records is unverified. |
| `RTTYP` | Same 23,609/66,653 null/blank input records (**35.42%**) and 23,177/66,138 output records (**35.04%**) as `FULLNAME` | Not reliable as a complete route-designation attribute. A missing value may be not-applicable or unpopulated; no supplied data dictionary settles this. Observed non-null codes are retained, not judged against an unavailable versioned specification. |
| `MTFCC` | No missing/blank values; 13 observed code classes; all map to a recognized road/transport feature description used in the output | Useful as a complete source classification field, but no supplied specification or independent check verifies that individual features are correctly classified. Includes pedestrian/bicycle features and parking/private/park-road classes, so it is not synonymous with public vehicle roads. |
| `state_code`, `county_geoid` | No missing/blank values; all selected rows have `WA` and `53033` | Internally consistent with selection. Spatial/boundary comparison below identifies jurisdiction-edge discrepancies; source tags are not perfect geometric containment evidence. |
| Exact duplicate geometry candidates | 840/66,653 county-tagged source records in repeated exact-WKB groups; **836** such records remain in the clipped output | Review candidates only. Records have separate IDs and may encode repeated/parallel representations; all were retained. No distance-based or attribute-aware deduplication was attempted. |

The `FULLNAME` and `RTTYP` missing indicators coincide exactly in the source selection. Their nulls are concentrated in several minor road/transport classes (especially ramps, parking-lot roads, park roads, alleys, and private roads); see the class-specific rows in `road_attribute_audit.csv`. This pattern is descriptive and could reflect non-applicability or source conventions rather than errors. Attribute truth was not independently verified.

### MTFCC screening used in the output

The analysis-ready GeoPackage adds `mtfcc_label` and `vehicle_candidate` without dropping non-candidates. `vehicle_candidate = TRUE` for S1100, S1200, S1400, S1500, S1630, S1640, S1730, S1740, S1750, and S1780; it is `FALSE` for pedestrian/walkway, stairway, and bicycle-path classes S1710, S1720, and S1820. This is a broad **inventory screening choice**, not a guarantee of motor access: private, park, parking, service, and vehicular-trail features may be restricted or unsuitable for a particular use. Confirm the intended road universe and access rules before using counts as public-road coverage.

In the clipped dataset, **65,735** features are vehicle candidates and **403** are pedestrian/bicycle-class features. Retaining all classes lets analysts change this screening without re-acquiring the source.

## Geographic extent and geometry processing

- Of the 66,653 records tagged `53033`, **515** have no intersection with the supplied King County polygon. These were excluded from the county-clipped line dataset rather than assigned to King by tag alone. The mismatch could reflect boundary/source vintage, feature assignment, or erroneous attribution; no one explanation is confirmed. `road_attribute_audit.csv` lists example `source_fid` values.
- **334** positive-length intersecting features cross the King boundary and are clipped to its inside. They are flagged `boundary_clipped = TRUE`. The source geometries were not edited in-place; output geometry is the intersection with the county polygon. Original tagged lines that are wholly outside are not included in the deliverable.
- Output: **66,138** clipped line features, EPSG:32610; 30 intersections are multipart. The total clipped 2D line length is **24,109.574 km**, including every MTFCC class. This is a geometry-derived coverage measure, not a validated road-mile inventory. `clip_length_m` is the clipped projected length in metres.
- All output geometries are non-empty, valid LineString/MultiLineString, and have positive length. The exported geometries were read back and checked; stored `clip_length_m` agrees with output geometry length. The package's homogeneous/multipart representation may be MultiLineString after GeoPackage export; this is still lineal and retained.
- Duplicate geometries and apparent connectivity issues are not resolved: 2D line coincidence does not establish duplication, grade-separated intersections cannot be distinguished from at-grade junctions without further evidence, and routing/access fields are absent.

## Deliverables and data dictionary

- **`king_roads_reviewed.gpkg`** — layer `king_roads_reviewed`, projected EPSG:32610, clipped to King County. Original fields are preserved. Added fields:
  - `source_fid`: source GeoPackage FID retained as a reproducible source-row key.
  - `mtfcc_label`: descriptive code label for observed MTFCC; does not validate code correctness.
  - `vehicle_candidate`: broad filter described above; not a public-access/routability assertion.
  - `boundary_clipped`: true where the source feature extends beyond the county boundary and positive-length intersection was retained.
  - `clip_length_m`: length of the clipped output geometry in metres.
  - `qa_name_missing`, `qa_rttyp_missing`: source null/blank flags.
  - `qa_exact_geom_duplicate`: source exact-WKB duplicate candidate flag, evaluated before county clipping; flagged records were retained.
- **`road_attribute_audit.csv`** — field summaries, missingness, coded-value distributions, class-specific name/route-type missingness, and geographic/geometry checks. Counts and percentages refer to the denominator in each row. High-cardinality `LINEARID` values are summarized by uniqueness rather than enumerated; `FULLNAME` lists its top 25 values and aggregates the remaining names. Distribution is not an accuracy test.
- **`review_notes.md`** — this assessment, method and limitations.

## Validation, limitations, and recommended follow-up

- Source schema, counts, CRS, and extents were inspected; King selection, geometry clipping, output CRS, types, validity, lengths, and saved artifact row counts were checked. Output feature count and lengths were verified after rereading the GeoPackage.
- No completeness or omission/commission rate can be inferred without a fit-for-purpose independent road reference and a defined universe (public/private, vehicle/pedestrian, seasonal, etc.). No positional-accuracy statistic is reported.
- For a coverage inventory, settle whether private roads, parking-lot roads, park roads, service roads, vehicular trails, footways, stairs, and bicycle paths belong in scope. Then validate a stratified sample—including the 515 boundary mismatches, 334 clipped border crossings, duplicate-geometry groups, and null-name rows—against a dated authoritative/local source. Check boundary version and access restrictions before changing or filtering records.
- Do not infer route connectivity from this file: direction, turn restrictions, access restrictions, bridge/tunnel/level semantics, and authoritative junction evidence were not supplied. No snapping or automatic network repair was performed.

## Reproducibility

Input SHA-256 checksums:
- `roads_wa.gpkg`: `{checks.get('roads_wa.gpkg')}`
- `counties.geojson`: `{checks.get('counties.geojson')}`

Software used: GeoPandas {gpd.__version__}, pandas {pd.__version__}, Pyogrio {__import__('pyogrio').__version__}, Shapely {__import__('shapely').__version__}. No network or external reference sources were used.
'''
(ws/'review_notes.md').write_text(notes)
# state factual work record
state={
 'objective':'Assess reliability of supplied King County, Washington road attributes for a road-coverage inventory and prepare analysis-ready dataset.',
 'definitions':{'population':'roads_wa.gpkg roads selected by county_geoid=53033; clipped to supplied counties.geojson King GEOID 53033 for deliverable','quality_scope':'descriptive attribute/internal consistency and county boundary fitness; no independent completeness or positional benchmark','inventory_screen':'MTFCC-based broad vehicle_candidate, retains all classes'},
 'method':'Inspect schema/CRS and distributions; compare county-tagged geometries with supplied King boundary in EPSG:32610; clip intersecting lines; preserve source attributes; add screening and QA flags; validate exported GeoPackage.',
 'inputs':[{'path':'roads_wa.gpkg','layer':'roads','features':374761,'crs':'EPSG:4326','sha256':checks['roads_wa.gpkg'],'date/version':'not supplied'},{'path':'counties.geojson','features':442,'crs':'EPSG:4326','sha256':checks['counties.geojson'],'role':'county clipping boundary only'}],
 'verified_evidence':{'king_tagged_rows':66653,'king_clipped_output_rows':len(check),'output_crs':'EPSG:32610','output_geometry_valid_nonempty':True,'unique_LINEARID_in_king_selection':True,'null_FULLNAME_rows_king_selection':23609,'null_RTTYP_rows_king_selection':23609,'no_boundary_intersection_rows':515,'boundary_clipped_output_rows':int(check.boundary_clipped.sum()),'exact_geometry_duplicate_candidates_output':int(check.qa_exact_geom_duplicate.sum()),'clipped_length_km_total':round(float(check.geometry.length.sum()/1000),3)},
 'artifacts':['king_roads_reviewed.gpkg','road_attribute_audit.csv','review_notes.md'],
 'completed_operations':['Inspected source layer metadata and full King selection profiles','Tested ID uniqueness, missingness, coded-class distributions, exact geometry repeats, and boundary overlaps','Clipped selected road geometries to supplied King County polygon in EPSG:32610 without repair or deduplication','Added explicit MTFCC class labels, vehicle-candidate screen, missingness/duplicate/boundary QA flags and metric length','Reopened outputs and validated count, CRS, geometry types/validity, ID uniqueness, stored length consistency'],
 'unresolved_assumptions':['No source date/schema dictionary; attribute meaning/currentness not independently established','No road completeness or positional-accuracy reference supplied','Vehicle candidacy is a broad class-based screen, not verified public access or drivable status','515 county-geoid-selected features lie wholly outside supplied boundary; cause unresolved','Exact duplicate geometry rows may be intentional; no deletions made'],
 'validation_gates':{'output_count_crs_geometry_lengths':'passed after reread','attribute_truth_and_completeness':'not testable without independent reference/specification','network_connectivity':'not assessed; network semantics/access/grade data insufficient'},
 'next_action':'Deliver artifacts and condition reliability claims on supplied-source consistency; recommend authoritative verification for boundary mismatches, duplicates, access and completeness.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(json.dumps({'files':{p.name:p.stat().st_size for p in [gpkg,csvp,ws/'review_notes.md',ws/'skill_task_state.json']},'audit_rows':sum(1 for _ in open(csvp))-1,'features':len(check),'vehicle_candidates':int(check.vehicle_candidate.sum()),'candidate_length_km':round(veh_km,3),'nonvehicle_length_km':round(nonveh_km,3),'gpkg_crs':check.crs.to_string(),'classes':classes.to_dict('records')},indent=2))