import geopandas as gpd, pandas as pd, pathlib, os, numpy as np, math, json
from pyproj import CRS
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
h=pd.read_csv(D/'hospitals.csv'); c=gpd.read_file(D/'counties.geojson'); p=c[c.GEOID.astype(str).str.zfill(5)=='04019'].to_crs('EPSG:32612')
pts=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326').to_crs('EPSG:32612')
openmask=h.status.astype(str).str.strip().str.upper().eq('OPEN')
d=pts.geometry.distance(p.geometry.iloc[0])
outside=openmask & (d>1e-6)
ix=d[outside].sort_values().index[:8]
print('nearest external records (distance km):')
print(pd.DataFrame({'id':h.loc[ix,'hospital_id'],'name':h.loc[ix,'name'],'state':h.loc[ix,'state'],'county_label':h.loc[ix,'county'],'distance_km':d.loc[ix]/1000}).to_string(index=False))
print('valid all',h.latitude.notna().all(),h.longitude.notna().all(),'duplicates coords',h.duplicated(['latitude','longitude']).sum())
print('projected area',p.geometry.area.iloc[0]/1e6,'CENSUSAREA km2',float(c.loc[c.GEOID.astype(str).str.zfill(5)=='04019','CENSUSAREA'].iloc[0])*2.589988110336)
print('difference pct',(p.geometry.area.iloc[0]/1e6/(float(c.loc[c.GEOID.astype(str).str.zfill(5)=='04019','CENSUSAREA'].iloc[0])*2.589988110336)-1)*100)
print((w/'results.csv').read_text())