import geopandas as gpd, pandas as pd, os, numpy as np
b=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(b,'lancaster_2020_population_tracts.gpkg')); f=gpd.read_file(os.path.join(b,'ida_2021_lancaster_footprint.gpkg'))
t['pop_n']=pd.to_numeric(t['P1_001N']); print(t['P1_001N'].dtype, t['ALAND'].dtype, t['AWATER'].dtype, 'sum',t['pop_n'].sum(), 'csv total',552984)
T=t.to_crs(26918); F=f.to_crs(26918); fu=F.geometry.union_all()
T['area_m2']=T.geometry.area; T['inter_m2']=T.geometry.intersection(fu).area; T['frac_geom']=T.inter_m2/T.area_m2; T['exp_geom']=T.pop_n*T.frac_geom
x=T[T.inter_m2>0].copy()
print('tracts overlap',len(x),'affected pop in intersecting tracts',x.pop_n.sum())
print('area union km2',fu.area/1e6,'tract area geom km2',T.area_m2.sum()/1e6)
print('estimate geom',x.exp_geom.sum(),'rounded',round(x.exp_geom.sum()),'fraction',x.exp_geom.sum()/T.pop_n.sum())
print(x[['GEOID','NAMELSAD','pop_n','area_m2','inter_m2','frac_geom','exp_geom','ALAND','AWATER']].to_string(index=False))