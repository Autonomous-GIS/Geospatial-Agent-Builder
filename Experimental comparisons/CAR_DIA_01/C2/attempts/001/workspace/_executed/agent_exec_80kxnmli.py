import os,pandas as pd,geopandas as gpd,pathlib
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(root/'hospitals.csv'); c=gpd.read_file(root/'counties.geojson')
metro=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
poly=c[(c.STATEFP.astype(str).str.zfill(2)=='48')&c.NAME.isin(metro)]
tx=d[d.state.eq('TX') & d.latitude.notna() & d.longitude.notna()].copy()
p=gpd.GeoDataFrame(tx,geometry=gpd.points_from_xy(tx.longitude,tx.latitude),crs=4326)
j=gpd.sjoin(p,poly[['NAME','geometry']],how='inner',predicate='within')
notcounty=j[~j.county.isin(metro)]
print('TX records with point within target counties:',len(j))
print('within target but county attribute outside list:',len(notcounty),notcounty[['hospital_id','name','county','NAME','latitude','longitude']].to_dict('records'))
# target county attribute but points outside target polygon?
scope=p[p.county.isin(metro)]; jj=gpd.sjoin(scope,poly[['NAME','geometry']],how='left',predicate='within')
print('selected by attribute',len(scope),'outside target polygons',jj.NAME.isna().sum())
print('source rows total',len(d),'state counts',d.state.value_counts().head().to_dict())
