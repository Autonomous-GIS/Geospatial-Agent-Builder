import geopandas as gpd, os, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'nta_population_brooklyn.gpkg')
g=gpd.read_file(p)
print(json.dumps(json.load(open(p+'.metadata.json')),indent=2))
print(g[['nta2020','ntaname','ntatype','total_population_estimate','age65_count_estimate','age65_share_pct','geography_support']].to_string(index=False))
print('\nnull counts',g[['total_population_estimate','age65_count_estimate','age65_share_pct']].isna().sum().to_dict())
print('\nTotals',g[['total_population_estimate','age65_count_estimate']].sum().to_dict())