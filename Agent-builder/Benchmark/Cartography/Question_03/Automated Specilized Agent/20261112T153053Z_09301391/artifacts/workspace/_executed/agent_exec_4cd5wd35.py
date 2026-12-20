import json, os, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; m=json.load(open(D+'/nta_population_brooklyn.gpkg.metadata.json')); print(json.dumps(m,indent=2))
a=gpd.read_file(D+'/nta_population_brooklyn.gpkg'); b=gpd.read_file(D+'/park_property_area_nta.gpkg')
print('pop rows',len(a),'unique nta',a.nta2020.nunique(),'park rows',len(b),'unique nta',b.nta2020.nunique(),'dup key',b.nta2020.duplicated().sum())
print('pop totals',a.total_population_estimate.sum(),a.age65_count_estimate.sum(),'share',a.age65_count_estimate.sum()/a.total_population_estimate.sum()*100)
print('park summary',b.park_property_m2.sum(), b.park_property_fraction.min(),b.park_property_fraction.max())
print('park nta diffs')
print(b[['nta2020','ntaname','park_property_m2','park_property_fraction','park_data_semantics']].head(20).to_string(index=False))
print('meta on park maybe')