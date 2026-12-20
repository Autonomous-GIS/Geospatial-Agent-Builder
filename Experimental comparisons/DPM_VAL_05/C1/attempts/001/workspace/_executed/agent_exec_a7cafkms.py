import geopandas as gpd,json,os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); c=json.load(open(p/'counties.geojson')); cf=next(x for x in c['features'] if x['properties']['GEOID']=='48201')
# geojson geom into gdf using from_features
cg=gpd.GeoDataFrame.from_features([cf],crs='EPSG:4326')
t=gpd.read_file(p/'tracts_tx.gpkg',where="STATEFP = '48' AND COUNTYFP = '201'")
print('tract valid',t.geometry.is_valid.sum(),len(t),'empty',t.geometry.is_empty.sum())
print('union area sqm 5070',t.to_crs(5070).geometry.union_all().area, 'sum shapes',t.to_crs(5070).geometry.area.sum())
print('county area 5070',cg.to_crs(5070).geometry.area.iloc[0], 'tracts ALAND',t.ALAND.sum())
print('county CENSUSAREA sqm',cf['properties']['CENSUSAREA']*2589988.110336)
# bounds overlap metrics
cgeom=cg.to_crs(5070).geometry.iloc[0]; tt=t.to_crs(5070)
out=tt.geometry.difference(cgeom).area.sum(); print('tract area outside county summed',out, 'percent',out/tt.geometry.area.sum()*100)
