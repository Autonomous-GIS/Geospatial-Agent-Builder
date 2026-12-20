import geopandas as gpd, os, numpy as np
D=os.environ['AGENT_DATA_DIR'];g=gpd.read_file(D+'/park_property_area_nta.gpkg')
for b,d in g[g.boroname.isin(['Brooklyn','Queens'])].groupby('boroname'):
 v=d.park_property_fraction*100
 inh=d[d.total_population_estimate.notna() & (d.total_population_estimate>=1000)].sort_values('park_property_fraction')
 print('\n',b,'median',round(v.median(),3),'Q1',round(v.quantile(.25),3),'Q3',round(v.quantile(.75),3),'mean',round(v.mean(),3),'N',len(d))
 print('inhabitant N >=1000',len(inh),'inhab median',round(inh.park_property_fraction.median()*100,3),'zero population-null',int(d.total_population_estimate.isna().sum()))
 for _,r in inh.head(8).iterrows(): print(r.nta2020,r.ntaname,round(r.park_property_fraction*100,3),int(r.total_population_estimate))
 print('<=1% with >=1000',sum(inh.park_property_fraction<.01),'<=3%',sum(inh.park_property_fraction<.03))