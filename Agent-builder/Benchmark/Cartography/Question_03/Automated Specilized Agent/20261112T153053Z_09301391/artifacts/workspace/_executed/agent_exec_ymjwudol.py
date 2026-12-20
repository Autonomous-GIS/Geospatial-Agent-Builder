import geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']+'/park_property_area_nta.gpkg'; b=gpd.read_file(p); b=b[b.borocode.astype(str)=='3'].to_crs('EPSG:2263'); b['calc_fraction']=b.park_property_m2/b.geometry.area
print('fraction max abs diff', (b.calc_fraction-b.park_property_fraction).abs().max())
print('range diff',b[['ntaname','park_property_fraction','calc_fraction']].head(5).to_string(index=False))
print('zero park',b.loc[b.park_property_fraction==0,'ntaname'].tolist())
print('null pop row names')
a=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/nta_population_brooklyn.gpkg'); print(a[a.age65_count_estimate.isna()][['nta2020','ntaname','total_population_estimate','age65_count_estimate']].to_string(index=False))