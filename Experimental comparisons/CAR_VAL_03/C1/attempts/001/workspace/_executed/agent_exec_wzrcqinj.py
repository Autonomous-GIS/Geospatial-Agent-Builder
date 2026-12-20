import geopandas as gpd,pandas as pd,os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'map_data.csv'); d=pd.read_csv(p)
g=gpd.GeoDataFrame(d,geometry=gpd.points_from_xy(d.longitude,d.latitude),crs='EPSG:4326').to_crs(32610)
print(g[['site_num','geometry']].assign(x=g.geometry.x,y=g.geometry.y)[['site_num','x','y']].to_string(index=False))
