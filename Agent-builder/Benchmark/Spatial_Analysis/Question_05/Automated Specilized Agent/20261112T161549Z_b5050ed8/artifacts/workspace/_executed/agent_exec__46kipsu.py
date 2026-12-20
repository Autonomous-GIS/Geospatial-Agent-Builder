import os, json
from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
parts=[gpd.read_file(f) for f in sorted(root.glob('nta_population_*.gpkg'))]
d=pd.concat(parts,ignore_index=True)
for b,g in d.groupby('boroname'):
 valid=g.age65_share_pct.notna()
 pop=g.total_population_estimate
 print(b,'NTAs',len(g),'valid',valid.sum(),'missing',(~valid).sum(),'pop all',pop.sum(),'valid pop',pop[valid].sum(),'coverage',pop[valid].sum()/pop.sum(),'missing names',g.loc[~valid,'ntaname'].tolist())
print('All valid-pop coverage',d.loc[d.age65_share_pct.notna(),'total_population_estimate'].sum()/d.total_population_estimate.sum())
print('valid source support labels',d.geography_support.dropna().unique())