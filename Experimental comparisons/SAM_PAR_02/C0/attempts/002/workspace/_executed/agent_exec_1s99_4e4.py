import geopandas as gpd, pandas as pd, numpy as np, os
from shapely.geometry import Point
root=os.environ['AGENT_DATA_DIR']; county=gpd.read_file(os.path.join(root,'counties.geojson'))
# Harris TX exact GEOID
hcounty=county[county.GEOID.astype(str).str.zfill(5)=='48201'].copy(); print(len(hcounty),hcounty[['NAME','GEOID']].to_dict('records'),hcounty.geometry.iloc[0].geom_type)
# coordinate points & project
h=pd.read_csv(os.path.join(root,'hospitals.csv'))
pts=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326)
# verify Harris geometry bounds points in TX nearby
hc=hcounty.to_crs(26915)
hp=pts.to_crs(26915)
print('harris county area',hc.geometry.area.sum()/1e6,'bounds',hc.total_bounds)
print('point in Harris',int(hp.within(hc.geometry.iloc[0]).sum()))
print('unique FIPS 48201',int((h.county_fips==48201).sum()), 'TX and name Harris',int(((h.state=='TX')&(h.county=='Harris')).sum()))
print('all points close 50km',int(hp.distance(hc.geometry.iloc[0]).le(50000).sum()))
print('county geometry valid?',hc.is_valid.tolist())