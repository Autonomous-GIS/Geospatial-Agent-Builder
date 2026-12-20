import os,geopandas as gpd,shapely,numpy as np
D=os.environ['AGENT_DATA_DIR']; x=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg')); a=x[x.nta2020=='BK0101'].iloc[0]
p=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg')); b=p[p.nta2020=='BK0101'].iloc[0]
g1=a.geometry;g2=b.geometry
print('crs',x.crs,p.crs,'types',g1.geom_type,g2.geom_type,'coords',len(g1.wkt),len(g2.wkt))
print('bounds1',g1.bounds,'bounds2',g2.bounds,'area1/2',g1.area,g2.area,'hausdorff',g1.hausdorff_distance(g2))
print('equals_exact tolerances',[(tol,g1.equals_exact(g2,tol)) for tol in [1e-8,1e-7,1e-6,1e-5,1e-4]])
print('wkt1',g1.wkt[:300]);print('wkt2',g2.wkt[:300])