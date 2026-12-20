import os,json
from pathlib import Path
import pandas as pd, geopandas as gpd
w=Path(os.environ['AGENT_WORKSPACE'])
r=pd.read_csv(w/'join_report.csv'); g=gpd.read_file(w/'king_tract_demographics.gpkg',layer='king_tract_demographics')
print('report\n',r.to_string(index=False)); print('fields',g.columns.tolist()); print('features',len(g),'unique',g.GEOID.nunique(),'crs',g.crs,'invalid',(~g.geometry.is_valid).sum(),'null geom',g.geometry.isna().sum())
print('rates min/max',g.below_poverty_pct_est.min(),g.below_poverty_pct_est.max(),'NA',g.below_poverty_pct_est.isna().sum())
print('outputs',[(p.name,p.stat().st_size) for p in [w/'king_tract_demographics.gpkg',w/'join_report.csv',w/'methods.md']])