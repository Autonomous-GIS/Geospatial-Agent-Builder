import geopandas as gpd,os,json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);W=Path(os.environ['AGENT_WORKSPACE'])
from shapely.ops import unary_union
p=gpd.read_file(D/'park_property_footprints_nyc.gpkg'); p=p[p.borough.astype(str).str.upper().eq('B')]
s=gpd.read_file(D/'schools_brooklyn.gpkg'); n=gpd.read_file(D/'nta_brooklyn.gpkg')
union=unary_union(n.geometry)
print('counts',len(p),len(s),len(n),'all CRS',p.crs,s.crs,n.crs)
print('schools outside NTA union',sum(not union.covers(g) for g in s.geometry))
print('parks outside NTA union',sum(not union.intersects(g) for g in p.geometry))
print('source data attributes date range parks acquisition',p.acquisitiondate.min(),p.acquisitiondate.max())
