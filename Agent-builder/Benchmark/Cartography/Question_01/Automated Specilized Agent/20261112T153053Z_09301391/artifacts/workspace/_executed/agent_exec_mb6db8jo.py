import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'nta_population_brooklyn.gpkg'); g=gpd.read_file(p)
print(g.groupby('ntatype',dropna=False).agg(n=('nta2020','size'),valid=('age65_share_pct','count'),pop=('total_population_estimate','sum')).to_string())
print(g.loc[g.age65_share_pct.notna() & (g.ntatype!='0'),['nta2020','ntaname','ntatype','total_population_estimate','age65_share_pct']].to_string(index=False))
print('invalid discrepancy',((g.age65_count_estimate/g.total_population_estimate*100-g.age65_share_pct).abs().max()))
print('features validity',g.geometry.is_valid.value_counts().to_dict(),'empty',g.geometry.is_empty.sum())
