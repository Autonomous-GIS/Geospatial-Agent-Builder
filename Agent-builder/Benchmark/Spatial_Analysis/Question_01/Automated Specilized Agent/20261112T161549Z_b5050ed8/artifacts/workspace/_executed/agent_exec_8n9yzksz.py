import os,geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']; n=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg')).to_crs(2263); a=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'))
x=n.merge(a[a.boroname=='Brooklyn'][['nta2020','park_property_m2','park_property_fraction']],on='nta2020')
x['calc_frac']=x.park_property_m2/(x.geometry.area*0.09290304)
x['frac_rel_error']=abs(x.calc_frac-x.park_property_fraction)/x.park_property_fraction.replace(0,np.nan)
print('fraction check max abs/relative',abs(x.calc_frac-x.park_property_fraction).max(),x.frac_rel_error.max())
print(x[x.nta2020.isin(['BK1401','BK1701','BK1202','BK1403','BK1101','BK1703'])][['nta2020','park_property_fraction','calc_frac','park_property_m2','geometry']].drop(columns='geometry').to_string(index=False))