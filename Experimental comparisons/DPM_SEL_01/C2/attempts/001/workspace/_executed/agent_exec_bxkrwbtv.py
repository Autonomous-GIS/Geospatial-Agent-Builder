import os,pathlib,pandas as pd,numpy as np,geopandas as gpd
src=pathlib.Path(os.environ['AGENT_DATA_DIR']); out=pathlib.Path(os.environ['AGENT_WORKSPACE']); df=pd.read_csv(src/'hospitals.csv'); df.insert(0,'source_row',np.arange(1,len(df)+1,dtype='int64'))
x=pd.to_numeric(df.longitude,errors='coerce'); y=pd.to_numeric(df.latitude,errors='coerce'); scope=df.state.eq('AZ')
polys=gpd.read_file(src/'counties.geojson'); azc=polys[polys.STATEFP.astype(str).str.zfill(2).eq('04')].copy(); azc['GEOID']=azc.GEOID.astype(str).str.zfill(5)
pts=gpd.GeoDataFrame(df.loc[scope].copy(),geometry=gpd.points_from_xy(x.loc[scope],y.loc[scope]),crs='EPSG:4326')
j=gpd.sjoin(pts,azc[['GEOID','NAME','geometry']],how='left',predicate='within').rename(columns={'NAME':'county_geom'})
j['county_fips_source5']=j.county_fips.astype('Int64').astype(str).str.zfill(5)
j['county_match']=j['county'].eq(j.county_geom)&j.county_fips_source5.eq(j.GEOID)
j['beds_reported']=pd.to_numeric(j.beds,errors='coerce'); j['is_open']=j.status.eq('OPEN'); j['is_closed']=j.status.eq('CLOSED')
# Full source-row check ledger; retain blank NA values where a non-AZ row is not checked against AZ polygons.
parse=x.notna()&y.notna(); finite=parse&np.isfinite(x)&np.isfinite(y); ranges=finite&x.between(-180,180)&y.between(-90,90)
check=pd.DataFrame({'source_row':df.source_row,'hospital_id':df.hospital_id,'source_state':df.state,'in_scope_AZ':scope,'coordinates_parse_ok':parse,'coordinates_finite':finite,'lonlat_range_ok':ranges,
 'inside_AZ_county':pd.Series(pd.NA,index=df.index,dtype='boolean'),'source_county_name_matches_spatial':pd.Series(pd.NA,index=df.index,dtype='boolean'),'source_county_fips_matches_spatial':pd.Series(pd.NA,index=df.index,dtype='boolean'),'included_in_hospital_layer':False,'exclusion_reason':'outside_requested_state','review_flag':''})
i=j.index
check.loc[i,'inside_AZ_county']=j.county_geom.notna().to_numpy()
check.loc[i,'source_county_name_matches_spatial']=j['county'].eq(j.county_geom).to_numpy()
check.loc[i,'source_county_fips_matches_spatial']=j.county_fips_source5.eq(j.GEOID).to_numpy()
check.loc[i,'included_in_hospital_layer']=True; check.loc[i,'exclusion_reason']=''
check.loc[i[~j.county_match.to_numpy()],'review_flag']='source_county_disagrees_with_point_overlay; inspect source attribution/coordinates'
check['hospital_id_unique']=~df.hospital_id.duplicated(keep=False); check['duplicate_coordinates_in_scope']=False
check.loc[i,'duplicate_coordinates_in_scope']=j.duplicated(['latitude','longitude'],keep=False).to_numpy()
# Aggregate counts by polygon membership (not source county claim).
agg=[]
for _,c in azc.iterrows():
 s=j[j.GEOID.eq(c.GEOID)]; b=s['beds_reported']; ob=s.loc[s['is_open'],'beds_reported']
 agg.append({'GEOID':c.GEOID,'county_name':c.NAME,'hospital_records':len(s),'open_records':int(s['is_open'].sum()),'closed_records':int(s['is_closed'].sum()),
 'beds_reported_sum':b.sum(min_count=1),'beds_known_records':int(b.notna().sum()),'beds_missing_records':int(b.isna().sum()),'open_beds_reported_sum':ob.sum(min_count=1)})
sumtab=azc.merge(pd.DataFrame(agg),on='GEOID',how='left',validate='one_to_one')
sumtab=sumtab[['GEOID','county_name','STATEFP','COUNTYFP','LSAD','CENSUSAREA','hospital_records','open_records','closed_records','beds_reported_sum','beds_known_records','beds_missing_records','open_beds_reported_sum','geometry']]
hosp=j.drop(columns=['index_right','county_fips_source5']).copy(); hosp['county_geoid']=hosp.GEOID.astype(str); hosp=hosp.drop(columns=['GEOID']); hosp['county_geom']=hosp.county_geom.astype(str); hosp=gpd.GeoDataFrame(hosp,geometry='geometry',crs='EPSG:4326')
check.to_csv(out/'import_checks.csv',index=False)
gpkg=out/'az_hospitals.gpkg'; gpkg.unlink(missing_ok=True)
hosp.to_file(gpkg,layer='hospitals',driver='GPKG',index=False)
sumtab.to_file(gpkg,layer='county_summary',driver='GPKG',mode='a',index=False)
print('open/closed',int(hosp.status.eq('OPEN').sum()),int(hosp.status.eq('CLOSED').sum()),'summary',int(sumtab.open_records.sum()),int(sumtab.closed_records.sum()))
print('mismatches',int((~hosp.county_match).sum()),'county totals',int(sumtab.hospital_records.sum()),'known/missing beds',int(hosp.beds.notna().sum()),int(hosp.beds.isna().sum()),'staff null',int(hosp.staff.isna().sum()))
print('check incl/excl',check.included_in_hospital_layer.sum(),(~check.included_in_hospital_layer).sum(),'coordinate nonrange',int((~check.lonlat_range_ok).sum()),'duplicate ids',int((~check.hospital_id_unique).sum()))