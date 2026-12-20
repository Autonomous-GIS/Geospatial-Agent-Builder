import geopandas as gpd, pandas as pd, os
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); tx=h[h.state.eq('TX')].copy(); counties=gpd.read_file(D+'/counties.geojson'); counties=counties[counties.STATEFP=='48'].copy()
pts=gpd.GeoDataFrame(tx,geometry=gpd.points_from_xy(tx.longitude,tx.latitude),crs='EPSG:4326')
j=gpd.sjoin(pts,counties[['GEOID','NAME','geometry']],how='left',predicate='within').rename(columns={'GEOID':'mapped_county_fips','NAME':'mapped_county'})
j['recorded_county_fips']=j['county_fips'].astype(str).str.replace(r'\.0$','',regex=True).str.zfill(5)
j['mapped_county_fips']=j['mapped_county_fips'].astype(str)
j['county_name_match']=j.county.str.strip().str.casefold().eq(j.mapped_county.str.strip().str.casefold())
j['county_fips_match']=j.recorded_county_fips.eq(j.mapped_county_fips)
j['audit_status']='MATCH'
j.loc[~j.county_name_match & ~j.county_fips_match,'audit_status']='NAME_AND_FIPS_MISMATCH'
j.loc[~j.county_name_match & j.county_fips_match,'audit_status']='NAME_MISMATCH'
j.loc[j.county_name_match & ~j.county_fips_match,'audit_status']='FIPS_MISMATCH'
print(j.audit_status.value_counts().to_dict()); print('any disagreement', (~(j.county_name_match & j.county_fips_match)).sum());
print(j.loc[j.audit_status!='MATCH',['hospital_id','county','recorded_county_fips','mapped_county','mapped_county_fips','audit_status','latitude','longitude']].to_string(index=False))