import geopandas as gpd, pandas as pd, os,pathlib
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(base/'hospitals.csv',dtype=str); c=gpd.read_file(base/'counties.geojson'); tx=h[h.state.eq('TX')].copy(); tx['lat']=pd.to_numeric(tx.latitude);tx['lon']=pd.to_numeric(tx.longitude)
pts=gpd.GeoDataFrame(tx,geometry=gpd.points_from_xy(tx.lon,tx.lat),crs='EPSG:4326')
ct=c[c.STATEFP.eq('48')][['GEOID','NAME','geometry']].rename(columns={'GEOID':'mapped_county_fips','NAME':'mapped_county'})
j=pts[['hospital_id','name','county','county_fips','geometry']].sjoin(ct,how='left',predicate='within')
j['name_match']=j.county.str.strip().str.casefold().eq(j.mapped_county.str.strip().str.casefold());j['fips_match']=j.county_fips.str.strip().eq(j.mapped_county_fips.str.strip())
cols=['hospital_id','name','county','county_fips','mapped_county','mapped_county_fips']
print('name mismatch\n',j[~j.name_match][cols].to_string(index=False)); print('fips mismatch\n',j[~j.fips_match][cols].to_string(index=False))
print('source coord precision ranges: decimals',tx.latitude.str.split('.').str[-1].str.len().value_counts().to_dict(),tx.longitude.str.split('.').str[-1].str.len().value_counts().to_dict())
print('source counties unique TX',tx.county.nunique(),'fips',tx.county_fips.nunique(),'county-fips pairs',tx[['county','county_fips']].drop_duplicates().shape[0])