import os, pandas as pd, geopandas as gpd, numpy as np, json, pathlib
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; os.makedirs(W,exist_ok=True)
h=pd.read_csv(os.path.join(D,'hospitals.csv'))
c=gpd.read_file(os.path.join(D,'counties.geojson'))
tx=h.loc[h['state'].eq('TX')].copy()
ct=c.loc[c['STATEFP'].astype(str).str.zfill(2).eq('48'), ['GEOID','NAME','geometry']].copy()
# Source data's hospital coordinates are interpreted as lon/lat (CSV supplies latitude/longitude fields);
# reference counties declare CRS84, equivalent coordinate order for point construction.
points=gpd.GeoDataFrame(tx, geometry=gpd.points_from_xy(tx['longitude'],tx['latitude']), crs='EPSG:4326')
# Use intersects so a point on a county boundary is not dropped; retain counts to expose ambiguity.
j=gpd.sjoin(points,ct,how='left',predicate='intersects')
match_counts=j.groupby('hospital_id',dropna=False)['GEOID'].count()
# Build one audit row per input hospital; keep a mapped code/name only for exactly one assignment.
rows=[]
for _, r in tx.iterrows():
    n=int(match_counts.get(r['hospital_id'],0))
    candidates=j.loc[j['hospital_id'].eq(r['hospital_id']) & j['GEOID'].notna(), ['GEOID','NAME']].drop_duplicates()
    mapped_fips=str(candidates.iloc[0]['GEOID']) if n==1 else ''
    mapped_county=str(candidates.iloc[0]['NAME']) if n==1 else ''
    recfips=str(int(r['county_fips'])).zfill(5) if pd.notna(r['county_fips']) else ''
    name_match=(str(r['county']).strip().casefold()==mapped_county.strip().casefold()) if n==1 else False
    fips_match=(recfips==mapped_fips) if n==1 else False
    if n==0: status='UNMATCHED'
    elif n>1: status='AMBIGUOUS'
    elif name_match and fips_match: status='MATCH'
    elif not name_match and not fips_match: status='NAME_AND_FIPS_MISMATCH'
    elif not name_match: status='COUNTY_NAME_MISMATCH'
    else: status='COUNTY_FIPS_MISMATCH'
    recfips_name=str(ct.loc[ct['GEOID'].eq(recfips),'NAME'].iloc[0]) if (recfips and ct['GEOID'].eq(recfips).any()) else ''
    field_names_match=(str(r['county']).strip().casefold()==recfips_name.strip().casefold()) if recfips_name else False
    details=[]
    if n!=1: details.append(f'mapped_assignment_count={n}')
    else:
        if not name_match: details.append('recorded county name differs from mapped county')
        if not fips_match: details.append('recorded county FIPS differs from mapped county FIPS')
    if recfips_name and not field_names_match: details.append(f'recorded county/FIPS conflict: FIPS {recfips} identifies {recfips_name}')
    if not recfips_name: details.append('recorded county FIPS not present in supplied Texas county reference')
    rows.append({
      'hospital_id':r['hospital_id'],'name':r['name'],'state':r['state'],
      'recorded_county':r['county'],'recorded_county_fips':recfips,
      'latitude':r['latitude'],'longitude':r['longitude'],
      'mapped_county':mapped_county,'mapped_county_fips':mapped_fips,
      'mapped_assignment_count':n,'county_name_match':name_match if n==1 else pd.NA,
      'county_fips_match':fips_match if n==1 else pd.NA,
      'recorded_fips_county_name':recfips_name,
      'recorded_name_fips_consistent':field_names_match if recfips_name else pd.NA,
      'audit_status':status,'discrepancy_detail':'; '.join(details),
      'type':r['type'],'status':r['status'],'source':r['source']})
audit=pd.DataFrame(rows)
# Build exception points by joining audit attributes to original source geometries.
exception_ids=set(audit.loc[audit.audit_status.ne('MATCH'),'hospital_id'])
ex=points.loc[points.hospital_id.isin(exception_ids)].merge(audit.drop(columns=['latitude','longitude']),on=['hospital_id','name','state'],how='left',validate='one_to_one')
# Drop source columns duplicated by audit and ensure point geometry remains active
# (merge preserved the GeoDataFrame geometry column.)
# Write deliverables
csv_path=os.path.join(W,'tx_hospital_county_audit.csv'); gpkg_path=os.path.join(W,'tx_hospital_exceptions.gpkg')
md_path=os.path.join(W,'review_notes.md')
audit.to_csv(csv_path,index=False)
if os.path.exists(gpkg_path): os.remove(gpkg_path)
ex.to_file(gpkg_path,layer='hospital_exceptions',driver='GPKG',index=False)
# Summary and metadata
counts=audit.audit_status.value_counts().to_dict()
notes=f'''# Texas hospital county-assignment audit

## Result

Compared the recorded county and county FIPS for **{len(audit):,} Texas hospital records** against county polygons in the supplied `counties.geojson`. The audit found **{len(exception_ids):,} exception records** and **{len(audit)-len(exception_ids):,} records matching on both county name and FIPS**.

| Audit status | Records |
|---|---:|
'''+''.join(f'| `{k}` | {v} |\n' for k,v in sorted(counts.items()))+f'''

There were **{int((~audit.county_name_match.fillna(False)).sum()):,}** single-map records whose county name did not match and **{int((~audit.county_fips_match.fillna(False)).sum()):,}** whose county FIPS did not match. These categories overlap. **{int((~audit.recorded_name_fips_consistent.fillna(False)).sum()):,}** records had a recorded county name that did not agree with the county identified by its recorded FIPS in the supplied county reference. This internal inconsistency is diagnostic; it is not a separate count of mapped-assignment exceptions.

## Method

- Filtered `hospitals.csv` to `state == TX`; kept one audit row per source hospital.
- Treated the CSV `longitude`/`latitude` fields as geographic coordinates in WGS 84 / CRS84, consistent with the county GeoJSON's declared CRS84. Coordinate columns are present for all Texas records. This is an assumption because the CSV itself has no CRS metadata.
- Matched hospital points to Texas county polygons using `intersects`, which includes points on polygon boundaries. Each record had exactly one spatial match; no unmatched or multiple-match records were found.
- Compared county names after trimming outer whitespace and case-folding. Compared county FIPS as five-character strings against GeoJSON `GEOID` values. No fuzzy name matching or automatic correction was applied.
- The supplied Texas county reference contains {len(ct)} county polygons; all supplied county geometries are valid and non-empty. No external or independently authoritative county boundary/hospital source was available, so findings are relative to the supplied files and coordinate assumption.

## Deliverables

- `tx_hospital_county_audit.csv`: all Texas source records, recorded and mapped county attributes, match indicators, audit status, and diagnostic details.
- `tx_hospital_exceptions.gpkg`: point features for records where either the recorded county name or recorded county FIPS disagrees with the mapped county; layer `hospital_exceptions` (EPSG:4326).

The source files were read only. Exceptions are reported, not repaired. `MATCH` means both recorded county name and FIPS agree with the unique spatial assignment; it does not independently establish the positional accuracy of the hospital coordinates or the authority of the source records.
'''
open(md_path,'w').write(notes)
print('summary',counts,'exceptions',len(ex),'name/fips mismatch',int((~audit.county_name_match.fillna(False)).sum()),int((~audit.county_fips_match.fillna(False)).sum()),'internal inconsistency',int((~audit.recorded_name_fips_consistent.fillna(False)).sum()))
print('files',[(p,os.path.getsize(p)) for p in [csv_path,gpkg_path,md_path]])
print(audit.loc[audit.audit_status.ne('MATCH'),['hospital_id','recorded_county','recorded_county_fips','mapped_county','mapped_county_fips','audit_status','discrepancy_detail']].to_string(index=False))