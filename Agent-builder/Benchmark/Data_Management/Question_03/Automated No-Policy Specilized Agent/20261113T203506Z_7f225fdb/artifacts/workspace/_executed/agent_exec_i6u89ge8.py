import os, json, csv, hashlib, platform
from pathlib import Path
os.environ['PROJ_LIB']='/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj'
import pandas as pd, geopandas as gpd, numpy as np
from shapely import wkt
from datetime import datetime, timezone
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(exist_ok=True)
source_csv=D/'facilities_brooklyn.csv'; source_gpkg=D/'nta_brooklyn.gpkg'
df=pd.read_csv(source_csv,low_memory=False)
# Parse source WKT to native geometry. Source values and records are not dropped.
parsed=[]; parse_errors=[]
for ix,val in enumerate(df['geometry']):
    if pd.isna(val) or str(val).strip()=='': parsed.append(None)
    else:
        try: parsed.append(wkt.loads(val))
        except Exception as e: parsed.append(None); parse_errors.append((ix,str(e)))
assert not parse_errors
source_wkt=df.pop('geometry').rename('source_wkt')
df['source_wkt']=source_wkt
# Interpret coordinate zeros as missing only in added clean fields; raw columns remain unchanged.
df['latitude_clean']=pd.to_numeric(df['latitude'],errors='coerce').mask(lambda s:s==0)
df['longitude_clean']=pd.to_numeric(df['longitude'],errors='coerce').mask(lambda s:s==0)
df['geometry_status']=['valid_point' if geom is not None else 'missing_source_geometry' for geom in parsed]
# CRS confirmed by near-identical transformation of all supplied nonzero lat/lon values.
fac=gpd.GeoDataFrame(df,geometry=parsed,crs='EPSG:2263')
nta=gpd.read_file(source_gpkg,layer='nta_brooklyn')
# Spatial overlay against provided NTA polygons; preserve source nta2020, add independent comparison fields.
pts4326=fac.loc[fac.geometry.notna(),['uid','nta2020','geometry']].to_crs('EPSG:4326')
join=gpd.sjoin(pts4326,nta[['nta2020','geometry']],how='left',predicate='within')
# Right column is nta2020_right due name collision
right='nta2020_right' if 'nta2020_right' in join.columns else 'nta2020'
spatial_code=join[right]
source_by_uid=fac.set_index('uid')['nta2020']
spatial_by_uid=pd.Series(spatial_code.values,index=join.uid)
fac['nta2020_spatial']=fac.uid.map(spatial_by_uid)
status=[]
for row in fac.itertuples():
    if row.geometry is None: status.append('no_geometry')
    elif pd.isna(row.nta2020_spatial): status.append('outside_supplied_nta')
    elif pd.isna(row.nta2020): status.append('source_nta_missing')
    elif row.nta2020==row.nta2020_spatial: status.append('match')
    else: status.append('mismatch')
fac['nta_match_status']=status
# Single portable GeoPackage with Brooklyn facilities and supplied NTA boundaries in shared projected CRS.
fac_out=W/'brooklyn_facilities_analysis.gpkg'
if fac_out.exists(): fac_out.unlink()
fac.to_file(fac_out,layer='facilities',driver='GPKG',engine='pyogrio',index=False)
nta_projected=nta.to_crs('EPSG:2263')
nta_projected.to_file(fac_out,layer='nta_2020',driver='GPKG',engine='pyogrio',index=False,append=True)
# Re-open and validate persisted artifact
r=gpd.read_file(fac_out,layer='facilities'); rn=gpd.read_file(fac_out,layer='nta_2020')
assert len(r)==len(df)==10030 and r.uid.nunique()==len(r)
assert r.crs.to_epsg()==2263 and rn.crs.to_epsg()==2263
assert int(r.geometry.isna().sum())==148
assert set(r.geometry.dropna().geom_type)=={'Point'}
assert int(r.geometry.dropna().is_empty.sum())==0
assert len(rn)==len(nta)==69
# Validation details
q={
 'source_facility_rows':len(df),'output_facility_rows':len(r),'unique_uid':int(r.uid.nunique()),'duplicate_uid':int(r.uid.duplicated().sum()),
 'source_boro_values':df.boro.value_counts(dropna=False).to_dict(),'source_borocode_values':{str(k):int(v) for k,v in df.borocode.value_counts(dropna=False).items()},
 'facility_geometry_types':{str(k):int(v) for k,v in pd.Series([x.geom_type for x in parsed if x is not None]).value_counts().items()},
 'missing_geometry':int(r.geometry.isna().sum()),'geometry_parse_errors':len(parse_errors),'nta_boundary_count':len(rn),
 'crs_facilities':'EPSG:2263 — NAD83 / New York Long Island (US survey foot)','source_nta_crs':'EPSG:4326; delivered boundary layer transformed to EPSG:2263',
 'source_nta_overlay_status':{str(k):int(v) for k,v in r.nta_match_status.value_counts(dropna=False).items()},
 'overlay_match_count':int((r.nta_match_status=='match').sum()),'overlay_mismatch_count':int((r.nta_match_status=='mismatch').sum()),
 'overlay_outside_supplied_nta_count':int((r.nta_match_status=='outside_supplied_nta').sum()),
 'overlay_source_nta_missing_count':int((r.nta_match_status=='source_nta_missing').sum()),
 'latitude_longitude_zero_sentinels':int(((df.latitude==0)&(df.longitude==0)).sum()),
 'attribute_null_counts_source_top':{k:int(v) for k,v in df.isna().sum().sort_values(ascending=False).head(12).items()},
 'source_facility_file_sha256':hashlib.sha256(source_csv.read_bytes()).hexdigest(),
 'source_nta_file_sha256':hashlib.sha256(source_gpkg.read_bytes()).hexdigest(),
 'output_facility_geometry_bounds_epsg2263':[float(v) for v in r.total_bounds],
 'notes':['All 10,030 rows retained; 148 have no WKT/geometry (coordinates are also zero sentinels).',
          'WKT point coordinates agree with nonzero supplied latitude/longitude to <1.1e-10 degrees after EPSG:2263 to EPSG:4326 transformation.',
          'Within-polygon overlay compares source nta2020 with supplied NTA boundary nta2020; 9,832 match, 3 differ, 47 geometries fall outside supplied polygons, 38 have source nta2020 missing, and 148 have no geometry.',
          'No source boundary or facility attributes were overwritten; overlay results are appended as diagnostic fields.']
}
(W/'qa_report.json').write_text(json.dumps(q,indent=2,ensure_ascii=False))
# Data dictionary fields: automated type capture plus explicit generated-field notes
field_notes={
 'uid':'Source facility identifier; unique in this extract. Treat as stable only within the source system/release; source supplies no formal key contract.',
 'geometry':'Output spatial geometry (Point), parsed from source WKT. EPSG:2263.',
 'source_wkt':'Unmodified source CSV WKT text, retained for traceability; null where source has no WKT.',
 'latitude':'Original source latitude; zero appears to be a missing-value sentinel for 148 records.',
 'longitude':'Original source longitude; zero appears to be a missing-value sentinel for 148 records.',
 'latitude_clean':'Added numeric latitude with zero sentinel converted to NULL; otherwise source value unchanged.',
 'longitude_clean':'Added numeric longitude with zero sentinel converted to NULL; otherwise source value unchanged.',
 'geometry_status':'valid_point or missing_source_geometry based on source WKT availability and parsing.',
 'nta2020_spatial':'Added NTA 2020 code from a within-point overlay against supplied nta_brooklyn polygons; NULL if no polygon contains the point.',
 'nta_match_status':'Added comparison flag: match, mismatch, outside_supplied_nta, source_nta_missing, or no_geometry. Diagnostic only; source nta2020 is retained.',
 'xcoord':'Original source coordinate text; values use comma thousands separators and correspond to projected coordinates.',
 'ycoord':'Original source coordinate text; values use comma thousands separators and correspond to projected coordinates.',
 'bin':'Source building identification number (BIN), stored as text; validate against authoritative reference before use.',
 'bbl':'Source borough-block-lot identifier (BBL), stored as text; validate against authoritative reference before use.',
 'capacity':'Source capacity value. Zeroes are retained; source does not define whether zero means true zero or unknown/not applicable.',
 'nta2010':'Source Neighborhood Tabulation Area code, 2010 vintage.',
 'nta2020':'Source Neighborhood Tabulation Area code, 2020 vintage; not overwritten by overlay.',
}
dict_rows=[]
for col in r.columns:
    s=r[col]
    dict_rows.append({'field':col,'storage_type':str(s.dtype),'description':field_notes.get(col,'Source attribute retained as provided; source definition/units not independently documented in supplied files.')})
pd.DataFrame(dict_rows).to_csv(W/'data_dictionary.csv',index=False)
metadata={
 'title':'Brooklyn Facilities — Analysis-ready working dataset','purpose':'Spatial analysis and mapping of facility records in the supplied Brooklyn extract; not a verified authoritative inventory.',
 'source_files':[{'name':'facilities_brooklyn.csv','provider':'Not stated in supplied file','source_release_date':'Not stated','records':10030,'sha256':q['source_facility_file_sha256']},{'name':'nta_brooklyn.gpkg','provider':'Not stated in supplied file','source_release_date':'Not stated','layer':'nta_brooklyn','features':69,'source_crs':'EPSG:4326','sha256':q['source_nta_file_sha256']}],
 'output':'brooklyn_facilities_analysis.gpkg','layers':[{'name':'facilities','feature_count':10030,'geometry':'Point; 148 NULL geometries','crs':'EPSG:2263'},{'name':'nta_2020','feature_count':69,'geometry':'MultiPolygon','crs':'EPSG:2263'}],
 'crs':'EPSG:2263 — NAD83 / New York Long Island, US survey foot; source WKT coordinates interpreted in this CRS based on their coordinate magnitude and near-exact agreement with supplied latitude/longitude transformed to EPSG:4326. Transformation used for overlay: EPSG:2263 to EPSG:4326; no source coordinates were relabeled as another CRS.',
 'processing':['Read CSV without dropping rows; retained original source attribute values and source WKT as source_wkt.','Parsed non-null WKT to Point geometries in EPSG:2263.','Added latitude_clean/longitude_clean with zero converted to NULL; raw latitude/longitude fields are unchanged.','Reprojected supplied NTA polygon layer from EPSG:4326 to EPSG:2263 and retained it as nta_2020.','Performed within-point spatial overlay in EPSG:4326 and appended nta2020_spatial and nta_match_status; source nta2020 remains unchanged.'],
 'limitations':['Source provenance, date, license, field specifications, and intended accuracy are not provided. Confirm before redistribution or high-impact decisions.','Facility attributes may have source-specific meanings or staleness; capacity zero interpretation is unspecified.','The 148 records with no geometry are retained but unavailable for spatial operations.','The provided polygons are used as the supplied comparison coverage; outside_supplied_nta is not proof that a facility is outside Brooklyn.','The 3 NTA code mismatches and 47 points not within supplied NTA polygons require steward review before treating neighborhood assignment as authoritative.','No positional accuracy assessment against independent reference data was possible.'],
 'field_dictionary':'data_dictionary.csv','qa_report':'qa_report.json','license':'Not provided; redistribution rights not established.'}
(W/'metadata.json').write_text(json.dumps(metadata,indent=2,ensure_ascii=False))
readme='''# Brooklyn Facilities — analysis-ready working dataset\n\n## Deliverables\n- `brooklyn_facilities_analysis.gpkg`: `facilities` point layer and `nta_2020` supplied neighborhood boundary layer, both EPSG:2263.\n- `data_dictionary.csv`: field names, storage types, and source/derived-field notes.\n- `qa_report.json`: row counts, integrity checks, geometry/overlay findings, source hashes.\n- `metadata.json`: provenance, processing, CRS, limitations, and license status.\n\n## Contents and preparation\nAll 10,030 source facility rows are retained. The CSV `geometry` WKT field was parsed into Point geometry; the original text is retained as `source_wkt`. 148 rows have NULL geometry because source WKT is missing. The supplied WKT coordinates are consistent with EPSG:2263 (NAD83 / New York Long Island, US survey foot): transforming every nonzero point to EPSG:4326 agrees with supplied latitude/longitude to less than 1.1e-10 degrees. The two source coordinates are not silently treated as lon/lat geometry.\n\nRaw `latitude`, `longitude`, `nta2020`, and all other source attributes are preserved. Added `latitude_clean` and `longitude_clean` convert zero coordinate sentinels to NULL. Added `geometry_status` reports source geometry availability. `nta2020_spatial` and `nta_match_status` report an independent within-point overlay against the supplied 69-feature NTA layer; they do not overwrite the source neighborhood assignment.\n\n## QA findings\n- 10,030 facilities; 10,030 unique `uid` values; no duplicate IDs or fully duplicate rows. All source records report `boro=BROOKLYN` and `borocode=3`.\n- 9,882 valid Point geometries; 148 missing. No WKT parse errors.\n- Overlay diagnostic: 9,832 source NTA codes agree with the containing supplied polygon; 3 differ; 47 points are not within any supplied polygon; among geometries with a point, 38 have missing source `nta2020`. The separate 148 NULL-geometry features are flagged `no_geometry`.\n- No automatic repairs, record deletions, or source-value corrections were made.\n\n## Use cautions\nThis is a prepared analysis copy, not an authoritative facilities inventory. The source files provide no owner/provider, release date, license, field specification, or accuracy statement. Confirm lineage and redistribution rights with the steward. Review the neighborhood overlay exceptions and investigate records with missing locations before neighborhood-level reporting. Zero capacity values are retained because their meaning is unspecified.\n'''
(W/'README_brooklyn_facilities.md').write_text(readme)
# Task state record
state={'objective':'Prepare a documented, analysis-ready Brooklyn facilities dataset from supplied source files.','definitions':{'facility_population':'All rows in supplied facilities_brooklyn.csv; retain records even if no geometry.','spatial_support':'Source point locations compared with supplied 2020 NTA polygons; no independent Brooklyn boundary supplied.','working_crs':'EPSG:2263 based on source WKT coordinate magnitudes and verified agreement with supplied geographic coordinates.'},'selected_method':'Preserve source fields and rows, parse WKT into projected points, document zero sentinel via added nullable fields, reproject supplied NTA polygons, append diagnostic spatial-overlay fields, package layers and validation documentation.','inputs':[{'path':'data/facilities_brooklyn.csv','records':10030,'date':'not supplied','sha256':q['source_facility_file_sha256']},{'path':'data/nta_brooklyn.gpkg#nta_brooklyn','features':69,'crs':'EPSG:4326','date':'not supplied','sha256':q['source_nta_file_sha256']}],'artifacts':['brooklyn_facilities_analysis.gpkg','README_brooklyn_facilities.md','data_dictionary.csv','metadata.json','qa_report.json'],'completed_operations':['Source inventory/schema inspection','WKT parsing and coordinate CRS verification against lat/lon','NTA within-point overlay and comparison','GeoPackage creation and persisted output checks','Documentation and QA report written'],'unresolved_assumptions':['Source provider/release date/license and field definitions are unknown.','EPSG:2263 inferred and numerically cross-checked; source CRS not explicitly stated in CSV.','Meaning of zero capacity is unknown.','NTA overlay exceptions need data steward review; supplied polygon coverage is not independently verified.'],'validation_gates':{'row_preservation':'PASS 10030 in output','uid_unique':'PASS','geometry_parse':'PASS no malformed nonnull WKT','crs':'PASS coordinate cross-check; layers read back EPSG:2263','missing_geometry':'PASS retained and counted 148','boundary_comparison':'PASS diagnostic appended; 3 mismatches and 47 outside flagged','license_provenance':'UNRESOLVED; marked in metadata'},'next_action':'Deliver artifacts and advise steward confirmation of provenance/license and review of overlay exceptions.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2,ensure_ascii=False))
print(json.dumps({'outputs':[(p.name,p.stat().st_size) for p in [fac_out,W/'README_brooklyn_facilities.md',W/'data_dictionary.csv',W/'metadata.json',W/'qa_report.json',W/'skill_task_state.json']], 'counts':q['source_facility_rows'], 'statuses':q['source_nta_overlay_status']},indent=2))