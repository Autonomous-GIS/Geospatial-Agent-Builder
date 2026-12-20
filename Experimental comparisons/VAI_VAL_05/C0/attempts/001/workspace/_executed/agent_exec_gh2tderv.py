import os
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; print(os.listdir(W))
import geopandas as gpd,pandas as pd
tr=gpd.read_file(os.path.join(D,'tracts_wa.gpkg')); king=tr[(tr.STATEFP=='53')&(tr.COUNTYFP=='033')]
a=pd.read_csv(os.path.join(D,'acs_wa.csv'),dtype={'GEOID':str}); print('tracts',len(king), 'acs rows',len(a)); print(a[a.GEOID.astype(str).str.startswith('53033')].shape); print(king.GEOID.head().tolist()); print(a[a.GEOID.astype(str).str.startswith('53033')].GEOID.head().tolist());
