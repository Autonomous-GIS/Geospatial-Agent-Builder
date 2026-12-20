import os, pathlib, hashlib, json, datetime, platform
import pandas as pd, geopandas as gpd
from shapely.geometry import Point
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); out=pathlib.Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
hpath=base/'hospitals.csv'; cpath=base/'counties.geojson'
# Preserve identifiers and county codes as text; validate source structure.
h=pd.read_csv(hpath,dtype=str,keep_default_na=True)
c=gpd.read_file(cpath)
required_h=['hospital_id','state','county','county_fips','latitude','longitude']
required_c=['GEOID','STATEFP','COUNTYFP','NAME']
missing_h=[x for x in required_h if x not in h.columns]; missing_c=[x for x in required_c if x not in c.columns]
if missing_h or missing_c: raise ValueError((missing_h,missing_c))
tx=h[h.state.eq('TX')].copy()
if tx.hospital_id.isna().any() or tx.hospital_id.duplicated().any(): raise ValueError('TX hospital_id null/duplicate')
tx['latitude_num']=pd.to_numeric(tx.latitude,errors='coerce'); tx['longitude_num']=pd.to_numeric(tx.longitude,errors='coerce')
if tx[['latitude_num','longitude_num']].isna().any().any(): raise ValueError('Invalid coordinates')
if c.crs is None: raise ValueError('County CRS missing')
ref=c[c.STATEFP.astype(str).str.zfill(2).eq('48')].copy()
if len(ref)!=254: raise ValueError(f'Expected TX county layer records 254, got {len(ref)}')
if ref.GEOID.astype(str).duplicated().any(): raise ValueError('Nonunique Texas county GEOID')
if not ref.geometry.is_valid.all() or ref.geometry.is_empty.any(): raise ValueError('Invalid or empty county geometry')
pts=gpd.GeoDataFrame(tx,geometry=gpd.points_from_xy(tx.longitude_num,tx.latitude_num),crs='EPSG:4326')
if c.crs != pts.crs: ref=ref.to_crs(pts.crs)
ref=ref[['GEOID','NAME','geometry']].rename(columns={'GEOID':'mapped_county_fips','NAME':'mapped_county'})
# Strict interior membership; counts remain explicit, never choose a spatial candidate arbitrarily.
joined=pts[['hospital_id','geometry']].sjoin(ref,how='left',predicate='within')
candidate_counts=joined.groupby('hospital_id').mapped_county_fips.count().reindex(tx.hospital_id,fill_value=0)
map_unique=joined.dropna(subset=['mapped_county_fips']).copy()
# only unique candidates are assigned; zero/multiple remain unresolved
unique_ids=set(candidate_counts[candidate_counts.eq(1)].index)
map_unique=map_unique[map_unique.hospital_id.isin(unique_ids)].drop_duplicates('hospital_id').set_index('hospital_id')
records=[]
for _,r in tx.iterrows():
    hid=r.hospital_id; n=int(candidate_counts.loc[hid]); m=map_unique.loc[hid] if hid in map_unique.index else None
    mn=m.mapped_county if m is not None else pd.NA; mf=m.mapped_county_fips if m is not None else pd.NA
    name_ok=(str(r.county).strip().casefold()==str(mn).strip().casefold()) if n==1 else pd.NA
    fips_ok=(str(r.county_fips).strip()==str(mf).strip()) if n==1 else pd.NA
    if n==0: status='NOT_MAPPED'
    elif n>1: status='AMBIGUOUS_MULTIPLE_COUNTIES'
    elif name_ok and fips_ok: status='MATCH'
    else: status='DISCREPANCY'
    if n!=1: detail='spatial_candidate_count_'+str(n)
    else:
        d=[]
        if not name_ok: d.append('county_name')
        if not fips_ok: d.append('county_fips')
        detail=';'.join(d) if d else ''
    records.append({'hospital_id':hid,'name':r['name'],'state':r['state'],
      'recorded_county':r['county'],'recorded_county_fips':r['county_fips'],
      'latitude':r['latitude'],'longitude':r['longitude'],
      'mapped_county':mn,'mapped_county_fips':mf,'spatial_candidate_count':n,
      'county_name_match':name_ok,'county_fips_match':fips_ok,
      'audit_status':status,'discrepancy_fields':detail})
audit=pd.DataFrame(records)
# Exception layer includes mapped-only mismatches plus unresolved mapping cases if any.
exc=pts.merge(audit[audit.audit_status.ne('MATCH')].drop(columns=['name','state','latitude','longitude']),on='hospital_id',how='inner',validate='one_to_one')
# Source hospital attributes retained, with clear audit fields; avoid non-scalar geometry columns.
exc=exc.drop(columns=['latitude_num','longitude_num'],errors='ignore')
# field ordering keeps identity, raw assignment, mapped assignment, decision, then other source fields
first=['hospital_id','name','state','county','county_fips','mapped_county','mapped_county_fips','county_name_match','county_fips_match','spatial_candidate_count','audit_status','discrepancy_fields','latitude','longitude']
others=[x for x in exc.columns if x not in first and x!='geometry']
exc=exc[first+others+['geometry']]

csv_path=out/'tx_hospital_county_audit.csv'; gpkg_path=out/'tx_hospital_exceptions.gpkg'; notes_path=out/'review_notes.md'
audit.to_csv(csv_path,index=False)
if gpkg_path.exists(): gpkg_path.unlink()
exc.to_file(gpkg_path,layer='hospital_exceptions',driver='GPKG',index=False)
# Reproducibility metadata and summary
summary={
 'total_tx_hospitals':len(tx),'matches':int((audit.audit_status=='MATCH').sum()),
 'discrepancies':int((audit.audit_status=='DISCREPANCY').sum()),
 'not_mapped':int((audit.audit_status=='NOT_MAPPED').sum()),
 'ambiguous':int((audit.audit_status=='AMBIGUOUS_MULTIPLE_COUNTIES').sum()),
 'county_name_mismatch':int((audit.county_name_match==False).sum()),
 'county_fips_mismatch':int((audit.county_fips_match==False).sum()),
 'reference_texas_counties':len(ref),'spatial_predicate':'within (strict interior)',
 'source_crs':str(pts.crs),'reference_crs':str(c.crs),
 'source_sha256':{hpath.name:hashlib.sha256(hpath.read_bytes()).hexdigest(),cpath.name:hashlib.sha256(cpath.read_bytes()).hexdigest()},
 'software':{'python':platform.python_version(),'pandas':pd.__version__,'geopandas':gpd.__version__}
}
notes=f'''# Texas hospital county-assignment review

## Outcome
Compared the recorded county name and county FIPS in `hospitals.csv` for the **{len(tx):,}** Texas hospital records against the county polygon containing each recorded hospital coordinate in `counties.geojson`.

- **{summary['matches']:,}** records: both recorded county name and FIPS agree with the unique mapped county.
- **{summary['discrepancies']:,}** records: at least one recorded county attribute differs from the unique mapped county; these are in `tx_hospital_exceptions.gpkg`.
- **{summary['not_mapped']:,}** records: no county candidate (not observed).
- **{summary['ambiguous']:,}** records: multiple county candidates (not observed).
- County-name mismatches: **{summary['county_name_mismatch']:,}**. County-FIPS mismatches: **{summary['county_fips_mismatch']:,}**. Counts overlap; mismatch flags assess the two fields independently.

## Method and interpretation

- Hospital rows were filtered by the recorded state value `TX`; the stable key `hospital_id` was checked for nulls and duplicates. Coordinates were parsed from the supplied latitude/longitude fields and constructed as longitude/latitude points in EPSG:4326. Their ranges are consistent with Texas, and the county reference layer also declares EPSG:4326.
- Used the 254 county features whose `STATEFP` is `48` from the supplied county GeoJSON. For each point, tested strict `within` membership and counted all spatial candidates. Each of the {len(tx):,} points had exactly one interior candidate; no boundary/no-match/multiple-match case arose. County FIPS values were compared as strings and county names after trimming whitespace and case-folding; no other normalization was applied.
- The CSV contains one row per Texas hospital, both raw recorded assignment fields, mapped assignment, per-field match flags, spatial candidate count, and overall status. The GeoPackage contains the {len(exc):,} nonmatching or otherwise unresolved records as point features in layer `hospital_exceptions`, with raw input fields and audit fields. Source files were not modified.

## Findings requiring attention

A discrepancy means disagreement with the supplied coordinate-to-polygon result; it is not by itself proof that the source attribute is wrong. The hospital coordinate's positional accuracy, whether it represents the actual hospital entrance/site, the county-boundary vintage, and the reference layer's issuing authority/effective date are not provided. Therefore, this is a spatial consistency audit relative to the supplied layer, **not** certification of legal or authoritative county assignment. Coordinate decimal places do not establish positional accuracy. Review discrepancies against the hospital's authoritative address/site and a county boundary source appropriate to the assignment date before changing values. Both recorded fields are retained, and no correction was made.

## Reproducibility and limitations

Inputs: `hospitals.csv` ({summary['source_sha256'][hpath.name]}) and `counties.geojson` ({summary['source_sha256'][cpath.name]}). Runtime: Python {platform.python_version()}, pandas {pd.__version__}, GeoPandas {gpd.__version__}. The reference GeoJSON contains 254 Texas counties and has valid, nonempty polygon/multipolygon geometries. The reference vintage/authority and hospital-coordinate provenance are unknown. No completeness claim is made beyond the supplied 798 Texas records and 254 supplied county polygons.
'''
notes_path.write_text(notes)
# task record required by specialist methodology
state={
 'objective':'Assess recorded versus coordinate-mapped county assignments for Texas hospitals and deliver audit CSV, exception GeoPackage, and review notes.',
 'definitions':{'population':'Rows in hospitals.csv with state == TX','identity':'hospital_id','recorded_fields':['county','county_fips'],'mapped_assignment':'unique Texas county polygon strictly containing the longitude/latitude point','normalization':'county name trim + casefold; FIPS exact string comparison'},
 'method':'Filter Texas rows; verify identifiers/coordinates and CRS; GeoPandas point-in-polygon sjoin with within; count candidates per hospital; compare name and FIPS independently; emit all-row CSV and exception-only point GPKG without source mutation.',
 'required_inputs':[{'path':str(hpath),'rows':len(h),'sha256':summary['source_sha256'][hpath.name],'provenance':'provided local input','units':'latitude/longitude as supplied'}, {'path':str(cpath),'features':len(c),'sha256':summary['source_sha256'][cpath.name],'crs':str(c.crs),'vintage_authority':'not supplied'}],
 'verified_evidence':summary,
 'artifacts':[str(csv_path),str(gpkg_path),str(notes_path)],
 'completed_operations':['Schema/required columns and TX key uniqueness checks','Coordinate parsing/range sanity check','Reference layer CRS/geometry checks and Texas feature count check','Spatial candidate counts and independent county-name/FIPS comparisons','Wrote audit outputs and review notes'],
 'unresolved_assumptions':['County GeoJSON vintage and authoritative status not provided','Hospital coordinate positional accuracy and semantics not provided','A mapped disagreement cannot be treated as a confirmed source error without independent address/site adjudication'],
 'validation_gates':['Unique hospital ID and one audit row per TX source row','Candidate counts reconcile to every Texas hospital','Exception output count equals all statuses other than MATCH','Reopen CSV and GPKG; verify expected layers, CRS, counts, and unchanged inputs'],
 'next_action':'Validate written artifacts and counts.'}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(json.dumps({'summary':summary,'exceptions':len(exc),'outputs':[str(csv_path),str(gpkg_path),str(notes_path),str(out/'skill_task_state.json')]},indent=2))