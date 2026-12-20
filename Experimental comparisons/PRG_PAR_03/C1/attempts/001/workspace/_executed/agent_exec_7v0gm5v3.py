import geopandas as gpd, pandas as pd, os, json
root=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(os.path.join(root,'counties.geojson'))
print(g.crs, g[g.GEOID=='48453'][['GEOID','NAME']])
d=pd.read_csv(os.path.join(root,'hospitals.csv'))
s=d[(d.state=='TX')&(d.county.str.upper()=='TRAVIS')&(d.status.str.upper()=='OPEN')].copy()
pts=gpd.GeoDataFrame(s,geometry=gpd.points_from_xy(s.longitude,s.latitude),crs='EPSG:4326').to_crs(32614)
poly=g[g.GEOID=='48453'].to_crs(32614).geometry.iloc[0]
dist=pts.geometry.distance(poly.boundary)
print(dist.describe().to_string()); print('within',pts.geometry.within(poly).sum(),'covers',poly.covers(pts.geometry.unary_union))
print(pd.DataFrame({'id':s.hospital_id,'name':s.name,'dist_m':dist}).sort_values('dist_m').head(8).to_string(index=False))