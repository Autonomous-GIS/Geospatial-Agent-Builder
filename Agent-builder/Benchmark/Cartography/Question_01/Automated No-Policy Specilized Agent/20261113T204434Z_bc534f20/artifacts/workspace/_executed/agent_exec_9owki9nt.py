from pathlib import Path
import os, geopandas as gpd, pandas as pd, json, math
w=Path(os.getenv('AGENT_WORKSPACE'))
for n in ['brooklyn_age65_share_briefing.pdf','brooklyn_age65_share_briefing.png','brooklyn_age65_share_data.csv','skill_task_state.json']:
 p=w/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
f=gpd.read_file(Path(os.getenv('AGENT_DATA_DIR'))/'nta_population_brooklyn.gpkg')
v=f.dropna(subset=['age65_share_pct'])
print('n, valid, missing:',len(f),len(v),f.age65_share_pct.isna().sum())
print('max:',v.loc[v.age65_share_pct.idxmax(),['ntaname','age65_share_pct']].to_dict())
print('min:',v.loc[v.age65_share_pct.idxmin(),['ntaname','age65_share_pct']].to_dict())
# verify final CSV preserves correct join ids and all source neighborhoods
c=pd.read_csv(w/'brooklyn_age65_share_data.csv')
print('csv rows',len(c),'unique IDs',c.map_id.nunique(),'id-to-name matches', bool((c.ntaname.sort_values().reset_index(drop=True)==f.ntaname.sort_values().reset_index(drop=True)).all()))
print('map source attribution line in generation script:',[x for x in (w/'_executed/agent_exec_iay1pccx.py').read_text().splitlines() if 'Sources:' in x][0])
