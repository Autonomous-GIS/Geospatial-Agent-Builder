import geopandas as gpd, os, pandas as pd
D=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(D+'/nta_population_brooklyn.gpkg'); b=gpd.read_file(D+'/park_property_area_nta.gpkg'); b=b[b.borocode.astype(str)=='3']
for nm,x in [('age count positive',a.age65_count_estimate.dropna().loc[lambda s:s>0]),('park frac positive',b.park_property_fraction.loc[lambda s:s>0])]:
 print(nm,len(x),'quantiles',x.quantile([.2,.4,.6,.8]).values)
 print(pd.qcut(x,5).value_counts().sort_index())
 for c in pd.qcut(x,5).cat.categories:
  vals=x[(x>c.left)&(x<=c.right)]; print('max',vals.max(),'min',vals.min(),'n',len(vals))