import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'nta_population_brooklyn.gpkg'); g=gpd.read_file(p)
print('rows',len(g),'names',g.ntaname.nunique(),'types',g.ntatype.value_counts(dropna=False).to_dict())
print('valid',g.age65_share_pct.notna().sum(),'missing',g.loc[g.age65_share_pct.isna(),['nta2020','ntaname','ntatype']].to_dict('records'))
v=g[g.age65_share_pct.notna()]
print('bounds',v.age65_share_pct.min(),v.age65_share_pct.max(),'median',v.age65_share_pct.median())
print('weighted total share',v.age65_count_estimate.sum()/v.total_population_estimate.sum()*100)
print('top',v.nlargest(6,'age65_share_pct')[['ntaname','total_population_estimate','age65_count_estimate','age65_share_pct']].to_dict('records'))
print('bottom',v.nsmallest(6,'age65_share_pct')[['ntaname','total_population_estimate','age65_count_estimate','age65_share_pct']].to_dict('records'))
print('sum populations',v.total_population_estimate.sum(),v.age65_count_estimate.sum())
print('other cols sample',g[['nta2020','pop_weighted','older_weighted']].head().to_string(index=False))