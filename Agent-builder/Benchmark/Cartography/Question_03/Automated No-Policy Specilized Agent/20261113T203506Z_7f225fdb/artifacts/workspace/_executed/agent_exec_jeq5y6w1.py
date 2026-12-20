import geopandas as gpd, os, numpy as np
b=os.environ['AGENT_DATA_DIR']
p=gpd.read_file(os.path.join(b,'nta_population_brooklyn.gpkg'))
k=gpd.read_file(os.path.join(b,'park_property_area_nta.gpkg'))
for name,x in [('pop',p),('park',k)]:
 print(name,len(x),x.boroname.value_counts(dropna=False).to_dict())
 if name=='pop':
  print('sums',x.age65_count_estimate.sum(),x.total_population_estimate.sum(),'share',x.age65_count_estimate.sum()/x.total_population_estimate.sum()*100)
  for col in ['age65_count_estimate','age65_share_pct']:
   print(col,'min',x[col].min(),'median',x[col].median(),'max',x[col].max())
  print(x.nlargest(8,'age65_count_estimate')[['ntaname','age65_count_estimate','age65_share_pct']].to_string(index=False))
  print('share top',x.nlargest(8,'age65_share_pct')[['ntaname','age65_count_estimate','age65_share_pct']].to_string(index=False))
 else:
  bk=x[x.boroname=='Brooklyn'].copy()
  print('Brooklyn n',len(bk),'sum park sqm',bk.park_property_m2.sum(),'sum nta m2',bk.to_crs(2263).area.sum())
  print('park share summary',bk.park_property_fraction.describe().to_dict())
  print('top',bk.nlargest(10,'park_property_fraction')[['ntaname','park_property_m2','park_property_fraction']].to_string(index=False))
  print('bottom',bk.nsmallest(10,'park_property_fraction')[['ntaname','park_property_m2','park_property_fraction']].to_string(index=False))
print('ids compare',len(set(p.nta2020)&set(k.nta2020)),len(set(p.nta2020)-set(k.nta2020)))
