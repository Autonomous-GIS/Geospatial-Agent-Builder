import geopandas as gpd,pandas as pd,os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
print(pd.read_csv(w/'cluster_summary.csv').to_string(index=False))
x=gpd.read_file(w/'clusters.gpkg');print('\nGPKG',len(x),x.crs,list(x.columns));print(x.drop(columns='geometry').to_string(index=False))
# existence + artifact sizes
for f in ['clusters.gpkg','cluster_summary.csv','analysis.py']:print(f,(w/f).stat().st_size)
