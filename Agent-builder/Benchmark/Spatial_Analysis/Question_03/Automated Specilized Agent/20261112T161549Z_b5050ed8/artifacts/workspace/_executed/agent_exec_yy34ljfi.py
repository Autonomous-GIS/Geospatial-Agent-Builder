import os,geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']
for b in ['brooklyn','queens']:
 n=gpd.read_file(f'{D}/nta_population_{b}.gpkg')
 print('\n',b)
 print(n[n.total_population_estimate.isna()][['nta2020','ntaname','total_population_estimate','age65_count_estimate','age65_share_pct','pop_weighted','older_weighted']].to_string(index=False))