import os,json,pandas as pd, geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str}); s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str})
p=p[p.countyname.isin(['Bronx','Kings','Queens'])].copy(); p['borough']=p.countyname.replace({'Kings':'Brooklyn'})
# validate selected sources and summary
print('PLACES tract duplicate ids',int(p.tractfips.duplicated().sum()),'asthma missing',p.casthma_crudeprev.isna().sum(),'adultpop missing',p.totalpop18plus.isna().sum(),'CI missing',p.casthma_crude95ci.isna().sum())
print('PLACES borough',p.groupby('borough').size().to_dict(),'pop type',p.totalpop18plus.dtype,'total adult pop',p.groupby('borough').totalpop18plus.sum().to_dict())
print('SVI duplicate ids',int(s.FIPS.duplicated().sum()),'target counts',s[s.STCNTY.astype(str).isin(['36005','36047','36081'])].groupby('STCNTY').size().to_dict())
# Correlate and median outcomes exactly
for c in ['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']:
 s[c]=pd.to_numeric(s[c],errors='coerce').mask(lambda z:z<0)
x=p.merge(s[['FIPS','RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']],left_on='tractfips',right_on='FIPS',how='left',validate='one_to_one')
print('SVI missing on matched',x[['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']].isna().sum().to_dict())
# exact GPKG reconciliation / validity / complete common geography
for b,f in [('Bronx','places_tracts_bronx.gpkg'),('Brooklyn','places_tracts_brooklyn.gpkg'),('Queens','places_tracts_queens.gpkg')]:
 g=gpd.read_file(os.path.join(D,f)); g['GEOID']=g.GEOID.astype(str)
 d=p[p.borough==b].set_index('tractfips')
 gvalid=g.geometry.is_valid
 print(b,'geo n',len(g),'crs',g.crs,'valid',int(gvalid.sum()),'invalid',int((~gvalid).sum()),'empty',int(g.geometry.is_empty.sum()),'unique geoid',g.GEOID.nunique(),'missing PLACES asthma',int(g.casthma_crudeprev.isna().sum()),'GEOID with PLACES',int(g.GEOID.isin(d.index).sum()))
 both=g.GEOID.isin(d.index)&g.casthma_crudeprev.notna()
 src=d.reindex(g.loc[both,'GEOID']).casthma_crudeprev.to_numpy(dtype=float)
 got=pd.to_numeric(g.loc[both,'casthma_crudeprev']).to_numpy(dtype=float)
 print(' matched asthma vals',both.sum(),'same source values',bool(np.allclose(src,got,equal_nan=True)),'max abs diff',float(np.max(np.abs(src-got))) if len(src) else None)
# intervals
ci=p.casthma_crude95ci.str.extract(r'\(?\s*([\d.]+)\s*,\s*([\d.]+)\s*\)?').astype(float)
w=ci[1]-ci[0]; p['ci_width']=w
print('CI parse missing',int(w.isna().sum()),'median width by borough',p.groupby('borough').ci_width.median().to_dict())
# SVI range and sentinel counts within county and exact numbers
raw=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str}); target=raw[raw.STCNTY.astype(str).isin(['36005','36047','36081'])]
print('SVI unmatched by county', {cnt:int(len(set(target.loc[target.STCNTY.astype(str)==cnt,'FIPS'])-set(p.loc[p.countyfips.astype(str)==cnt,'tractfips']))) for cnt in ['36005','36047','36081']})
# output artifacts exist
for f in ['borough_summary.csv','asthma_svi_bronx_brooklyn_queens.png','skill_task_state.json']:
 print('artifact',f,os.path.exists(os.path.join(W,f)),os.path.getsize(os.path.join(W,f)) if os.path.exists(os.path.join(W,f)) else None)
