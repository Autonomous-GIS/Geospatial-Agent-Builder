import os, subprocess, pathlib, textwrap
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'tiled_roads.py'
s=p.read_text()
# Probe standalone grid calculations for the failing construction.
import geopandas as gpd, shapely, numpy as np, math
from shapely.geometry import LineString
county=gpd.read_file(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson',where="GEOID='04013'").to_crs('EPSG:26912').geometry.iloc[0]
minx,miny,maxx,maxy=county.bounds; t=25000; ox=math.floor(minx/t)*t; oy=math.floor(miny/t)*t
line=LineString([(ox+100,oy+100),(ox+3*t+100,oy+100)])
pt=shapely.point_on_surface(line)
print('bounds',county.bounds,'origin',ox,oy,'point',pt.wkt,'floats',(shapely.get_x(pt)-ox)/t,(shapely.get_y(pt)-oy)/t)
print(s[s.index('def adversarial_ownership_test'):s.index('def main')])