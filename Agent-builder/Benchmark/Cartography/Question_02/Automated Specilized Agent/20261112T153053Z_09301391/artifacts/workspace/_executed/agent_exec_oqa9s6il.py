import os,json,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']
for f in ['nta_population_brooklyn.gpkg.metadata.json','nta_population_queens.gpkg.metadata.json']:
 print(f, json.load(open(os.path.join(D,f))))
x=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'))
for bor,g in x.groupby('boroname'):
 print('\n',bor,'n',len(g),'names',g.ntaname.nunique())
 for c in ['park_property_m2','park_property_fraction','shape_area','total_population_estimate','age65_share_pct']:
  print(c,'null',g[c].isna().sum(),'min/max/mean',g[c].min(),g[c].max(),g[c].mean())
 print('sorted low fraction:')
 print(g.nsmallest(10,'park_property_fraction')[['nta2020','ntaname','park_property_m2','park_property_fraction','shape_area','total_population_estimate']].to_string(index=False))
 print('high fraction')
 print(g.nlargest(5,'park_property_fraction')[['nta2020','ntaname','park_property_fraction']].to_string(index=False))
print('\nborough vals',x.boroname.value_counts().to_dict())
print('any dup',x.nta2020.duplicated().sum(),'geometry valid',x.geometry.is_valid.sum(),len(x),'bounds',x.total_bounds)
print('park semantics',x.park_data_semantics.unique())