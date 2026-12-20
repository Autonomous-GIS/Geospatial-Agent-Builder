import geopandas as gpd,pandas as pd,os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']);g=gpd.read_file(root/'tracts_az.gpkg');h=pd.read_csv(root/'hospitals.csv')
print('pinal',sum(g.GEOID.str.startswith('04021')),'geoids unique',g.GEOID.is_unique)
print(h.state.value_counts(dropna=False).to_dict()); print(h.status.value_counts(dropna=False).to_dict()); print('open AZ',((h.state=='AZ')&(h.status=='OPEN')).sum()); print('coord null', h[['latitude','longitude']].isna().any(axis=1).sum())
print(g[g.GEOID.str.startswith('04021')][['GEOID','INTPTLAT','INTPTLON']].head().to_string(index=False))