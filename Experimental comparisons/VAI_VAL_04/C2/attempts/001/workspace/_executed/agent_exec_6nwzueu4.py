import os, pandas as pd, geopandas as gpd,pathlib
from shapely.ops import unary_union
from shapely.geometry import Point
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(r/'pm25_daily.csv',parse_dates=['date_local']); d=d[(d.state_fips==42)&(d.date_local.dt.year==2024)&d.pm25_daily_mean.notna()&(d.pm25_daily_mean>=0)]; s=d.groupby(['state_fips','county_fips','site_num'],as_index=False).agg(lat=('latitude','mean'),lon=('longitude','mean'))
t=gpd.read_file(r/'tracts_pa.gpkg'); t=t[(t.STATEFP.astype(str).str.zfill(2)=='42')&(t.COUNTYFP.astype(str).str.zfill(3)=='003')].to_crs(26918); sg=gpd.GeoDataFrame(s,geometry=gpd.points_from_xy(s.lon,s.lat),crs=4326).to_crs(26918)
u=unary_union(t.geometry); dist=sg.geometry.apply(lambda p:p.distance(u)); outside=s.county_fips.astype(int)!=3
print('nearest outside to tract edge m:',round(dist[outside].min(),2),'key',s.loc[dist[outside].idxmin(),['county_fips','site_num','lat','lon']].to_dict())
print('inside sites count and min max outside distances',sum(~outside),dist[outside].describe().to_dict())
print('CSV'); print(pd.read_csv(pathlib.Path(os.environ['AGENT_WORKSPACE'])/'population_claim_check.csv').to_string(index=False))