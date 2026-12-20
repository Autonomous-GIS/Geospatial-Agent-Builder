import os, json, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
from PIL import Image
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(base/'tracts_az.gpkg'); a=pd.read_csv(base/'acs_az.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str}); out=pd.read_csv(ws/'map_data.csv',dtype={'GEOID':str})
# independent source-to-output check on selected valid and no-data rows
x=g.merge(a,on='GEOID',how='inner',validate='one_to_one',suffixes=('_g','_a'))
p=x[(x.STATEFP=='04')&(x.COUNTYFP=='021')].copy()
p['calc']=100*p.below_poverty_est/p.poverty_universe_est.replace({0:np.nan})
t=out.merge(p[['GEOID','calc','below_poverty_est','poverty_universe_est']],on='GEOID',validate='one_to_one',suffixes=('_out','_src'))
print('input counts',len(g),g.GEOID.nunique(),len(a),a.GEOID.nunique(),'Pinal',len(p),'unmatched',len(g.merge(a,on='GEOID',how='left',indicator=True).query("_merge != 'both'")))
print('independent ratio discrepancy',np.nanmax(np.abs(t.poverty_rate_pct-t.calc)))
print('source row zero denominator',p.loc[p.poverty_universe_est.eq(0),['GEOID','below_poverty_est','poverty_universe_est']].to_dict('records'))
print('CRS',g.crs,'geometry invalid',int((~g.geometry.is_valid).sum()),'empty',int(g.geometry.is_empty.sum()))
print('outputs exist',{n:(ws/n).exists() for n in ['map.png','map_data.csv','decision_note.md','analysis.py']},'note words',len((ws/'decision_note.md').read_text().split()),'image',Image.open(ws/'map.png').size)
