import pandas as pd, geopandas as gpd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(r/'hospitals.csv', low_memory=False)
x=d[(d.state=='AZ')&(d.county=='Pima')&(d.county_fips==4019)&(d.status=='OPEN')].copy()
print('selected',len(x)); print(x[['hospital_id','name','state','county','county_fips','latitude','longitude','type','status']].to_string(index=False))
g=gpd.read_file(r/'counties.geojson'); c=g[(g.STATEFP=='04')&(g.COUNTYFP=='019')]
print('county records',len(c),c[['GEOID','NAME']].to_dict('records'), 'bounds',c.total_bounds)
pts=gpd.GeoDataFrame(x,geometry=gpd.points_from_xy(x.longitude,x.latitude),crs='EPSG:4326')
print('within',pts.geometry.apply(lambda q:c.geometry.iloc[0].covers(q)).sum(),'outside',len(x)-pts.geometry.apply(lambda q:c.geometry.iloc[0].covers(q)).sum())
print('outside rows')
print(pts.loc[~pts.geometry.apply(lambda q:c.geometry.iloc[0].covers(q)),['hospital_id','latitude','longitude','type']].to_string(index=False))