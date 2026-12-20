import os,json
from pathlib import Path
import pandas as pd, geopandas as gpd, numpy as np, rasterio
from PIL import Image
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
v=pd.read_csv(w/'mapped_values.csv',dtype={'GEOID':str})
a=pd.read_csv(d/'acs_pa.csv',dtype={'GEOID':str}); a['county']=a.county.astype(str).str.zfill(3); a['state']=a.state.astype(str).str.zfill(2); a=a[(a.state=='42')&(a.county=='027')]
assert len(a)==41 and len(v)==41 and set(a.GEOID)==set(v.GEOID)
j=v.merge(a[['GEOID','below_poverty_est','poverty_universe_est']],on='GEOID',suffixes=('_out','_in'),validate='one_to_one')
assert np.allclose(j.below_poverty_est_out,j.below_poverty_est_in,equal_nan=True)
assert np.allclose(j.poverty_universe_est_out,j.poverty_universe_est_in,equal_nan=True)
valid=j.poverty_universe_est_in>0
assert np.allclose(j.loc[valid,'poverty_rate_pct'],100*j.loc[valid,'below_poverty_est_in']/j.loc[valid,'poverty_universe_est_in'])
print('ACS source checks: rows',len(a),'below>universe',int((a.below_poverty_est>a.poverty_universe_est).sum()),'negative numerator/denom',int(((a.below_poverty_est<0)|(a.poverty_universe_est<0)).sum()),'zero denom',int((a.poverty_universe_est==0).sum()))
print('CSV developed fields range',v.developed_landcover_pixels.min(),v.valid_landcover_pixels.min(),v.developed_land_share_pct.min(),v.developed_land_share_pct.max())
print('note includes caveats',all(s in (w/'design_note.txt').read_text() for s in ['vintage','n=20','zero']))
for f in ['centre_poverty_map.png','centre_developed_map.png']:
 im=Image.open(w/f); im.verify(); print(f,im.size)
print('state objective',json.loads((w/'skill_task_state.json').read_text())['objective'])