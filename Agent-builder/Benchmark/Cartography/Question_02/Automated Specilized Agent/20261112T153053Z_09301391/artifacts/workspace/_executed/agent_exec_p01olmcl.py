import os,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']
for b in ['Brooklyn','Queens']:
 a=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'));a=a[a.boroname==b]
 p=gpd.read_file(os.path.join(D,'nta_population_'+b.lower()+'.gpkg'))
 m=a[['nta2020','geometry']].merge(p[['nta2020','geometry']],on='nta2020',suffixes=('_a','_b'))
 hd=[ga.hausdorff_distance(gb) for ga,gb in zip(m.geometry_a,m.geometry_b)]
 area_rel=[abs(ga.area-gb.area)/max(ga.area,gb.area) for ga,gb in zip(m.geometry_a,m.geometry_b)]
 print(b,'N',len(m),'max Hausdorff degrees',max(hd),'median',np.median(hd),'max rel planar area discrepancy',max(area_rel),'all equal within 1e-8',sum(ga.equals_exact(gb,1e-8) for ga,gb in zip(m.geometry_a,m.geometry_b)))