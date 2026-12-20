import geopandas as gpd, os, pandas as pd, numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'nta_population_brooklyn.gpkg')
g=gpd.read_file(p)
valid=g.age65_share_pct.notna()
print('valid',valid.sum(),'missing rows',len(g)-valid.sum())
print('valid pop',g.loc[valid,'total_population_estimate'].sum(),'all known pop',g.total_population_estimate.sum(),'share coverage pop',g.loc[valid,'total_population_estimate'].sum()/g.total_population_estimate.sum())
print('valid weighted pct',g.loc[valid,'age65_count_estimate'].sum()/g.loc[valid,'total_population_estimate'].sum()*100)
print('null rows')
print(g.loc[~valid,['nta2020','ntaname','total_population_estimate','age65_count_estimate','age65_share_pct','ntatype']].to_string(index=False))
print('bad ratios', ((g.loc[valid,'age65_count_estimate']/g.loc[valid,'total_population_estimate']*100-g.loc[valid,'age65_share_pct']).abs().max()))
print('classes')
bins=[0,10,15,20,25,100]
print(pd.cut(g.loc[valid,'age65_share_pct'],bins, right=False).value_counts().sort_index().to_dict())
print('top/bottom')
cols=['nta2020','ntaname','total_population_estimate','age65_count_estimate','age65_share_pct']
print(g.loc[valid].nlargest(5,'age65_share_pct')[cols].to_string(index=False))
print(g.loc[valid].nsmallest(5,'age65_share_pct')[cols].to_string(index=False))