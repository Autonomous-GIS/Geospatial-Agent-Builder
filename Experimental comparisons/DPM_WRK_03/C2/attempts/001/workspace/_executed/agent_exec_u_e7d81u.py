import pandas as pd, geopandas as gpd, pathlib, os
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(r/'hospitals.csv'); t=d[(d.state.eq('FL'))&d.county.eq('Broward')]
print('n',len(t),'statuses',t.status.value_counts().to_dict(),'types',t.type.value_counts(dropna=False).to_dict(),'beds null',t.beds.isna().sum(),'ID distinct',t.hospital_id.nunique())
print(t[['hospital_id','name','latitude','longitude','beds','type','status','county_fips']].sort_values('hospital_id').to_string(index=False))
print('county-only/state mismatches across whole data rows based on FIPS? target candidates county labels')
print(d[(d.county_fips.eq(12011)) & (~(d.state.eq('FL') & d.county.eq('Broward')))].to_string(index=False))
print('target field samples strings', {c:sorted(t[c].dropna().astype(str).unique().tolist()) for c in ['name','county','state','status','type']})
co=gpd.read_file(r/'counties.geojson'); c=co[co.GEOID.eq('12011')]; print(c[['GEOID','NAME','STATEFP','COUNTYFP']].to_dict('records'))
if len(c):
 pts=gpd.GeoDataFrame(t.copy(),geometry=gpd.points_from_xy(t.longitude,t.latitude),crs='EPSG:4326'); print('within',pts.geometry.within(c.geometry.iloc[0]).sum(),'intersects',pts.geometry.intersects(c.geometry.iloc[0]).sum())
 print('outside',pts.loc[~pts.geometry.intersects(c.geometry.iloc[0]),['hospital_id','latitude','longitude']].to_dict('records'))
print('coord extrema all target',t[['longitude','latitude']].agg(['min','max']).to_dict())