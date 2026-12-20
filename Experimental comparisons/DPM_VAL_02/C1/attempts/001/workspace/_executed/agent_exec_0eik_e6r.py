import geopandas as gpd, pandas as pd, os
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(os.path.join(D,'hospitals.csv')); c=gpd.read_file(os.path.join(D,'counties.geojson')); tx=h[h.state.eq('TX')].copy(); ct=c[c.STATEFP.eq('48')].copy(); txg=gpd.GeoDataFrame(tx,geometry=gpd.points_from_xy(tx.longitude,tx.latitude),crs='EPSG:4326'); j=gpd.sjoin(txg,ct[['GEOID','NAME','geometry']],how='left',predicate='intersects').drop_duplicates('hospital_id').copy()
j['recfips']=j.county_fips.astype(int).astype(str).str.zfill(5); j['nm']=j.county.str.strip().str.casefold().eq(j.NAME.str.casefold()); j['fm']=j.recfips.eq(j.GEOID)
print(pd.crosstab(j.nm,j.fm)); print('mismatches')
for _,r in j[~(j.nm&j.fm)].sort_values(['county','NAME']).iterrows():print(r.hospital_id, r.county, r.recfips, '=>',r.NAME,r.GEOID,'name',r.nm,'fips',r.fm)
# Check recorded name/fips consistency against polygons
lookup=ct.set_index('GEOID').NAME.to_dict(); j['record_fips_name']=j.recfips.map(lookup); print('record fips points county',j[j.recfips.isin(lookup)].shape[0]); print('fips-name internal conflict',sum(j.record_fips_name.str.casefold().ne(j.county.str.casefold())))