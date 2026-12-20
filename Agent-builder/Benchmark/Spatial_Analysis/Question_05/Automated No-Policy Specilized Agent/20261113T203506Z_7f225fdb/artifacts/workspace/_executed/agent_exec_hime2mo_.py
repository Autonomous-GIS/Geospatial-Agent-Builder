import geopandas as gpd, pandas as pd, os, json
p=os.path.join(os.environ['AGENT_WORKSPACE'],'older_resident_spatial_autocorrelation.gpkg')
x=gpd.read_file(p)
print('readback',len(x),'valid',x.geometry.is_valid.all(),'HH_FDR',int(x.high_high_FDR05.sum()),'fields',len(x.columns))
print(x.loc[x.high_high_FDR05,['borough','ntaname','age65_share_pct','local_p_perm','local_p_BH']].to_string(index=False))
print('state exists',os.path.exists(os.path.join(os.environ['AGENT_WORKSPACE'],'skill_task_state.json')))