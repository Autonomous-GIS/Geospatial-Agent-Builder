import os,pandas as pd, geopandas as gpd,numpy as np
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'travis_clustering_robustness.csv'
d=pd.read_csv(p,dtype={'GEOID':str})
print('shape',d.shape,'defs',d.neighbor_definition.value_counts().to_dict(),'unique tracts',d.GEOID.nunique(),'nan',int(d.isna().sum().sum()))
for defn,part in d.groupby('neighbor_definition'):
 print('\n',defn)
 print(part.groupby('local_cluster_fdr_05').size().to_dict())
 print('HH',part.loc[part.local_cluster_fdr_05.eq('high-high'),['GEOID','tract_name','poverty_rate_pct','local_p_fdr_bh']].to_string(index=False))
 print('low-low avg',part.loc[part.local_cluster_fdr_05.eq('low-low'),'poverty_rate_pct'].mean())
# join geometry to output only displayed names of added HH
