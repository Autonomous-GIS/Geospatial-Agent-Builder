import geopandas as gpd,os,pandas as pd
p=os.environ['AGENT_WORKSPACE']; g=gpd.read_file(os.path.join(p,'validated_facilities.gpkg')); counties=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')); poly=counties[counties.GEOID=='04019'].to_crs(g.crs).geometry.iloc[0]
row=g[g.hospital_id==7885739].iloc[0]
print(row[['hospital_id','name','latitude','longitude','county','status']].to_dict()); print(row.geometry.x,row.geometry.y,'within',poly.covers(row.geometry),'dist',poly.distance(row.geometry),'bounds',poly.bounds)
nearest=poly.boundary.interpolate(poly.boundary.project(row.geometry)); print(nearest.x,nearest.y)