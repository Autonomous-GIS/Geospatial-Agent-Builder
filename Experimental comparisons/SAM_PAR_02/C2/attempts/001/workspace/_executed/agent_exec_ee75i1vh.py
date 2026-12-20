import pandas as pd, geopandas as gpd, numpy as np
from shapely.geometry import Point
from pathlib import Path
r=Path('/tmp/gis_run_3nd1jyz6/input')
df=pd.read_csv(r/'hospitals.csv'); c=gpd.read_file(r/'counties.geojson')
h=c.loc[c.GEOID=='48201']
print('Harris polygons',len(h), 'name',h.NAME.tolist())
print('hospital records',len(df),'invalid latlong',((df.latitude.abs()>90)|(df.longitude.abs()>180)|df[['latitude','longitude']].isna().any(axis=1)).sum(),'duplicate ids',df.hospital_id.duplicated().sum(),'duplicate coord',df.duplicated(['latitude','longitude']).sum())
print('statuses',df.status.value_counts(dropna=False).to_dict(), 'TX count', (df.state=='TX').sum())
if len(h):
 h=h.to_crs(26915); buf=h.geometry.iloc[0].buffer(25000)
 p=gpd.GeoDataFrame(df,geometry=gpd.points_from_xy(df.longitude,df.latitude),crs=4326).to_crs(26915)
 print('within output buffer',int(p.geometry.intersects(buf).sum()),'within harris',int(p.geometry.intersects(h.geometry.iloc[0]).sum()),'within expanded 70km',int(p.geometry.intersects(buf.buffer(45000)).sum()))
 print('bbox',h.total_bounds, 'area km2',h.geometry.area.sum()/1e6)
 print('within buffer status',p.loc[p.geometry.intersects(buf),'status'].value_counts().to_dict())
 print('within buffer fips',p.loc[p.geometry.intersects(buf),'county_fips'].value_counts().head(15).to_dict())