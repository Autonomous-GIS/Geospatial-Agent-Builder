import os,pathlib,pandas as pd,geopandas as gpd
from shapely.ops import unary_union
b=pathlib.Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(b/'tracts_pa.gpkg'); uni=unary_union(list(t[t.GEOID.astype(str).str.startswith('42027')].to_crs('EPSG:32618').geometry)); h=pd.read_csv(b/'hospitals.csv',dtype={'hospital_id':'string'}); h=h[h.status.eq('OPEN')]
g=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(32618); g['d']=g.geometry.distance(uni)/1000
s=g[g.d<=10].sort_values('d'); print('sites dist <=10 from tracts',len(s));print(s[['hospital_id','name','state','county','county_fips','type','d']].to_string(index=False))
