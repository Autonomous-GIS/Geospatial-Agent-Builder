import geopandas as gpd, os, pandas as pd, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'nta_population_brooklyn.gpkg'); g=gpd.read_file(p)
print('null NTAs:',g.loc[g.age65_share_pct.isna(),['nta2020','ntaname','total_population_estimate','age65_count_estimate']].to_dict('records'))
print('calculation discrepancies:',int(((g.age65_count_estimate/g.total_population_estimate*100-g.age65_share_pct).abs()>1e-6).sum()))
print('coverage',g.total_population_estimate.notna().sum(),g.total_population_estimate.sum(),g.age65_count_estimate.sum())
print('share summary',g.age65_share_pct.describe().round(2).to_dict())
for a,b in [(0,10),(10,15),(15,20),(20,25),(25,100)]:
 print(a,b,int(((g.age65_share_pct>=a)&(g.age65_share_pct < b)).sum()))
for nm in ['Spring Creek-Starrett City','Bay Ridge','Coney Island-Sea Gate']:
 print(g.loc[g.ntaname==nm,['nta2020','ntaname','total_population_estimate','age65_count_estimate','age65_share_pct']].to_dict('records'))