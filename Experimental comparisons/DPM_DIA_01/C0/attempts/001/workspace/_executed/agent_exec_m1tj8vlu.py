import geopandas as gpd, os
from shapely.geometry import Point
c=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/counties.geojson'); geom=c[c.GEOID=='53033'].geometry.iloc[0]
for p in [(-122.326,47.48),(-122.326,47.387),(-121.879,47.432),(-122.5,47.5),(-121.1,47.5)]:print(p,geom.covers(Point(*p)),geom.distance(Point(*p)))
