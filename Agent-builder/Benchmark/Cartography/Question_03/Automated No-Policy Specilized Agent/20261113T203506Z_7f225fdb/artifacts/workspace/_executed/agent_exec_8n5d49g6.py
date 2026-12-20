import geopandas as gpd,os
b=os.environ['AGENT_DATA_DIR'];p=gpd.read_file(os.path.join(b,'nta_population_brooklyn.gpkg'))
print('null count',p.age65_count_estimate.isna().sum(),'zero count',(p.age65_count_estimate==0).sum(),'null pct',p.age65_share_pct.isna().sum())
print(p[p.age65_share_pct.isna()][['ntaname','age65_count_estimate','total_population_estimate']].to_string(index=False))