from pathlib import Path
from PIL import Image
import pandas as pd,os
w=Path(os.environ['AGENT_WORKSPACE']);
for f in ['centre_poverty_map.png','centre_developed_map.png','mapped_values.csv','design_note.md']:
 p=w/f; print(f,p.exists(),p.stat().st_size if p.exists() else None)
for f in ['centre_poverty_map.png','centre_developed_map.png']:
 im=Image.open(w/f); print(f,im.format,im.size,im.mode)
d=pd.read_csv(w/'mapped_values.csv');print('csv',len(d),d.GEOID.nunique(),d.poverty_rate_pct.isna().sum(),d.developed_share_pct.isna().sum(),d.columns.tolist());print(d[d.poverty_rate_pct.isna()][['GEOID','tract_name','poverty_universe_est']].to_dict('records')); print(d[['poverty_rate_pct','developed_share_pct']].describe().round(2).to_string())