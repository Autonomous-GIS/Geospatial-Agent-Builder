import geopandas as gpd, os, pandas as pd, json
D=os.environ['AGENT_DATA_DIR']; p=os.path.join(D,'nta_population_brooklyn.gpkg')
g=gpd.read_file(p)
print('n',len(g),'null shares',g.age65_share_pct.isna().sum(),'boros',g.boroname.value_counts().to_dict())
cols=['nta2020','ntaname','total_population_estimate','age65_count_estimate','age65_share_pct','geography_support']
print('\nTOP SHARE')
print(g.sort_values('age65_share_pct',ascending=False)[cols].head(12).to_string(index=False))
print('\nTOP COUNT')
print(g.sort_values('age65_count_estimate',ascending=False)[cols].head(12).to_string(index=False))
print('\nBOTTOM')
print(g.sort_values('age65_share_pct')[cols].head(6).to_string(index=False))
print('\nmetadata fields aggregate')
for c in ['total_population_estimate','age65_count_estimate','age65_share_pct']:
 print(c,g[c].sum(),g[c].min(),g[c].max())