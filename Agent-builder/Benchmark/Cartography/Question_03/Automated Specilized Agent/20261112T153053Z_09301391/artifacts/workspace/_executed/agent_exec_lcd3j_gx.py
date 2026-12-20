import geopandas as gpd, os, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(D+'/nta_population_brooklyn.gpkg'); b=gpd.read_file(D+'/park_property_area_nta.gpkg'); b=b[b.borocode.astype(str)=='3']
for col,x in [('older count',a.age65_count_estimate.dropna()),('park fraction',b.park_property_fraction.dropna())]:
 print('\n',col,'n',len(x)); print('quant',x.quantile([.2,.4,.6,.8]).to_list());
 # exact bins with pandas qcut
 cls=pd.qcut(x,5,duplicates='drop'); print(cls.value_counts().sort_index().to_string())
 print('sorted values around cuts')
 for v in x.quantile([.2,.4,.6,.8]): print(x[x.eq(v)].shape[0],x[x.le(v)].max(),int((x.lt(v)).sum()),int((x.le(v)).sum()))