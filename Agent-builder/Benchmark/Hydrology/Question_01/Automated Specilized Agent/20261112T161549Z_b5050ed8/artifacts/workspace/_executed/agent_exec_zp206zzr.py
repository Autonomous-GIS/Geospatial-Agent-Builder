import os, geopandas as gpd, pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'H02_regional.gpkg')
# all HUC12 units whose downstream chain eventually reaches outlet-containing unit
h=g[g.huc12.notna()].copy(); target='020503061107'
by={r.huc12:r for _,r in h.iterrows()}
selected={target}; changed=True
while changed:
 changed=False
 for _,r in h.iterrows():
  if r.tohuc in selected and r.huc12 not in selected:
   selected.add(r.huc12); changed=True
print('target', target, by[target]['name'])
print('selected n',len(selected),'area sum km2',h[h.huc12.isin(selected)].areasqkm.sum(),'sum acres mi2',h[h.huc12.isin(selected)].areasqkm.sum()/2.58999)
print(h[h.huc12.isin(selected)][['huc12','name','tohuc','areasqkm']].sort_values('huc12').to_string(index=False))
print('any missing upstream/crosslinked?')
print('all selected tohuc', sorted(set(h[h.huc12.isin(selected)].tohuc)-set(h.huc12)))
print('huc8 summaries')
print(g[g.huc8.notna()][['huc8','name','areasqkm']].to_string(index=False))
# huc12 area totals per prefix
h['huc8prefix']=h.huc12.str[:8]
print('huc12 totals by huc8:',h.groupby('huc8prefix').agg(n=('huc12','size'),area=('areasqkm','sum')).to_dict('index'))
