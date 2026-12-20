import geopandas as gpd, fiona, os, numpy as np
from shapely.geometry import shape
from shapely.ops import nearest_points
roads=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg'); kg=roads[roads.county_geoid=='53033'].copy()
with fiona.open(os.environ['AGENT_DATA_DIR']+'/counties.geojson') as s: king=shape(next(f['geometry'] for f in s if f['properties']['GEOID']=='53033'))
b=gpd.GeoSeries([king],crs=4326).to_crs(32610).iloc[0]; g=kg.to_crs(32610)
out=[(i,x.distance(b),x.length,kg.iloc[i].LINEARID,kg.iloc[i].FULLNAME,kg.iloc[i].geometry.representative_point().x,kg.iloc[i].geometry.representative_point().y) for i,x in enumerate(g.geometry) if not x.intersects(b)]
out=sorted(out,key=lambda x:-x[1]); print('max distances m top:',out[:10]); print('distance quantiles',np.quantile([x[1] for x in out],[0,.5,.9,.99,1]))
# outside lines bounding locations, county neighbor boundary
print('county boundary area, road count ranges')
