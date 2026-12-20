import geopandas as gpd, pandas as pd, os, json
ws=os.environ['AGENT_WORKSPACE']; p=os.path.join(ws,'older_resident_spatial_autocorrelation.gpkg')
g=gpd.read_file(p)
print('output',len(g),'crs',g.crs,'valid',bool(g.geometry.is_valid.all()),'fields', [c for c in ['age65_share_pct','local_p_perm','local_p_BH_all_114','high_high_FDR05_all_114'] if c in g.columns])
print(g.loc[g.high_high_FDR05_all_114,['borough','ntaname','age65_share_pct','local_p_perm','local_p_BH_all_114']].to_string(index=False))
print('csv',len(pd.read_csv(os.path.join(ws,'older_resident_local_statistics.csv'))),'state',json.load(open(os.path.join(ws,'skill_task_state.json')))['objective'])
for b in ['brooklyn','queens']:
 d=g[g.borough==b]
 print(b,'n',len(d),'share range',d.age65_share_pct.min(),d.age65_share_pct.max(),'null',d.age65_share_pct.isna().sum())