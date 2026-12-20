import geopandas as gpd,pandas as pd,os
r=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(os.path.join(r,'hospitals.csv')); s=d[(d.state=='AZ')&(d.county_fips==4019)&(d.status=='OPEN')]; pts=gpd.GeoDataFrame(s,geometry=gpd.points_from_xy(s.longitude,s.latitude),crs=4326).to_crs(32612)
print(pts[['hospital_id','beds']].assign(x=pts.geometry.x.round(-2),y=pts.geometry.y.round(-2)).sort_values('x').to_string(index=False))
print(pts.geometry.x.min(),pts.geometry.x.max(),pts.geometry.y.min(),pts.geometry.y.max())