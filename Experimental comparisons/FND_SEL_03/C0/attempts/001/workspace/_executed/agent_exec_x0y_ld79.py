import geopandas as gpd, pandas as pd, numpy as np, os
from shapely.geometry import Point
p=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
counties=gpd.read_file(p+'/counties.geojson'); county=counties[counties.GEOID.astype(str)=='42027'].copy().to_crs(26918)
print('county area km2',county.geometry.area.iloc[0]/1e6)
h=pd.read_csv(p+'/hospitals.csv'); h=h[(h.status.astype(str).str.upper()=='OPEN') & h.latitude.notna() & h.longitude.notna()].copy()
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(26918)
# point distance to county geometry
hg['dist_county_m']=hg.geometry.distance(county.geometry.iloc[0])
use=hg[hg.dist_county_m<=10000].copy(); print('open candidates',len(hg),'within range',len(use)); print(use[['hospital_id','name','state','county','type','dist_county_m']].to_string(index=False))
