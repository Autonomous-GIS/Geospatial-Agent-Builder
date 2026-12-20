import geopandas as gpd, pandas as pd, os
r=os.environ['AGENT_DATA_DIR'];
d=pd.read_csv(os.path.join(r,'hospitals.csv')); s=d[(d.state=='AZ')&(d.county_fips==4019)&(d.status=='OPEN')]
g=gpd.read_file(os.path.join(r,'counties.geojson')); county=g[g.GEOID.astype(str)=='04019'].geometry.iloc[0]
pts=gpd.GeoSeries(gpd.points_from_xy(s.longitude,s.latitude),crs='EPSG:4326')
print('within',sum(county.covers(p) for p in pts),'outside ids',s.loc[[not county.covers(p) for p in pts],'hospital_id'].tolist())
print('libs check')
