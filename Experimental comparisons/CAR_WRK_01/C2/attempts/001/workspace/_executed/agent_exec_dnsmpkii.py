import os
from pathlib import Path
import pandas as pd,numpy as np
from PIL import Image
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
v=pd.read_csv(w/'mapped_values.csv',dtype={'GEOID':str}); a=pd.read_csv(d/'acs_pa.csv',dtype={'GEOID':str}); a['county']=a.county.astype(str).str.zfill(3); a['state']=a.state.astype(str).str.zfill(2); a=a[(a.state=='42')&(a.county=='027')]
j=v.merge(a[['GEOID','below_poverty_est','poverty_universe_est']],on='GEOID',suffixes=('_out','_in'),validate='one_to_one')
exp=100*j.below_poverty_est_in/j.poverty_universe_est_in; ok=j.poverty_universe_est_in>0
err=np.max(np.abs(j.loc[ok,'poverty_rate_pct'].to_numpy()-exp[ok].to_numpy()))
print('source join',len(a),len(v), 'poverty pct max rounding diff',err,'below>universe',int((a.below_poverty_est>a.poverty_universe_est).sum()),'negative input counts',int(((a.below_poverty_est<0)|(a.poverty_universe_est<0)).sum()),'zero denominator',int((a.poverty_universe_est==0).sum()))
assert len(a)==41 and len(v)==41 and set(a.GEOID)==set(v.GEOID) and err<0.000051
print('CSV developed min/max %',v.developed_land_share_pct.min(),v.developed_land_share_pct.max(),'missing',v.developed_land_share_pct.isna().sum())
print('note caveats',[(s,s in (w/'design_note.txt').read_text()) for s in ['vintage','n=20','zero']])
for f in ['centre_poverty_map.png','centre_developed_map.png']:
 im=Image.open(w/f); im.verify(); im=Image.open(w/f); print(f, im.size)
