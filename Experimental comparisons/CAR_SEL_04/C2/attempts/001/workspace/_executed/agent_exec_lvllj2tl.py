import pandas as pd, geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv');h=h[(h.state=='PA')&(h.county_fips==42027)&(h.status=='OPEN')];g=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326').to_crs(26918)
print(g[['hospital_id','type']].assign(x=g.geometry.x,y=g.geometry.y).to_string(index=False))