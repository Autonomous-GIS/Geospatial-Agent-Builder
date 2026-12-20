import geopandas as gpd, os, json, numpy as np
from pathlib import Path
f=gpd.read_file(Path(os.getenv('AGENT_DATA_DIR'))/'nta_population_brooklyn.gpkg')
v=f.age65_share_pct.dropna()
print('n',len(f),'valid',len(v),'null',f.age65_share_pct.isna().sum(),'min/max',v.min(),v.max(),'mean unweighted',v.mean())
print('quantiles',v.quantile([0,.2,.4,.6,.8,1]).to_dict())
print('sorted low/high')
print(f.loc[v.index,['ntaname','age65_share_pct']].sort_values('age65_share_pct').head(5).to_string(index=False))
print(f.loc[v.index,['ntaname','age65_share_pct']].sort_values('age65_share_pct',ascending=False).head(5).to_string(index=False))
print('metadata')
m=json.loads((Path(os.getenv('AGENT_DATA_DIR'))/'nta_population_brooklyn.gpkg.metadata.json').read_text())
print(json.dumps(m,indent=2))
