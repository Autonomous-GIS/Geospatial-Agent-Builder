import os,geopandas as gpd,pandas as pd
from pathlib import Path
r=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'roads_wa.gpkg');r['wkb']=r.geometry.to_wkb();du=r[r.wkb.duplicated(keep=False)]
for wkb,g in list(du.groupby('wkb'))[:5]:
 print(g[['LINEARID','county_geoid','FULLNAME','RTTYP','MTFCC']].to_dict('records'),'geom length',round(g.geometry.iloc[0].length,7))
