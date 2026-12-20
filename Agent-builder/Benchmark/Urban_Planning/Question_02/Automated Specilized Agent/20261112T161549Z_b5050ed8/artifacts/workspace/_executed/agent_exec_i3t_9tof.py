import os, geopandas as gpd, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
p=gpd.read_file(D/'bronx_housing_population_allocated.gpkg');e=gpd.read_file(D/'bronx_housing_equal_nta_allocated.gpkg');g=gpd.read_file(D/'nta_bronx.gpkg')
for code in ['BX0101','BX0901','BX2791','QN0151']:
 print('\n',code)
 for name,df in [('base',g),('pop',p),('equal',e)]:
  r=df.loc[df.nta2020==code].iloc[0]
  geom=r.geometry
  print(name,'geom type',geom.geom_type,'bounds',tuple(round(v,8) for v in geom.bounds),'area_deg2',geom.area,'ncoords',sum(len(poly.exterior.coords) for poly in geom.geoms) if geom.geom_type=='MultiPolygon' else len(geom.exterior.coords))
 gb=g.loc[g.nta2020==code].iloc[0].geometry; gp=p.loc[p.nta2020==code].iloc[0].geometry; ge=e.loc[e.nta2020==code].iloc[0].geometry
 for name,h in [('pop',gp),('equal',ge)]:
  inter=gb.intersection(h).area; union=gb.union(h).area
  print(' base vs',name,'intersection-over-union',inter/union if union else None,'symmetric diff ratio',gb.symmetric_difference(h).area/union if union else None)
print('\nper-layer extents')
for name,df in [('base',g),('pop',p),('equal',e)]: print(name,df.total_bounds)
