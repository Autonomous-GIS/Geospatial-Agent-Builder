import os, subprocess, sys, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
p=subprocess.run([sys.executable,'-m','pytest','-q',str(w/'test_analysis.py')],capture_output=True,text=True); print('pytest',p.returncode,p.stdout,p.stderr[-300:])
df=pd.read_csv(w/'results.csv',dtype={'GEOID':str}); g=gpd.read_file(D/'tracts_wa.gpkg'); g=g[(g.STATEFP.astype(str)=='53')&(g.COUNTYFP.astype(str)=='033')].to_crs('EPSG:5070')
g['area']=g.geometry.area; g['compact']=4*np.pi*g.geometry.area/(g.geometry.length**2)
x=df.merge(g[['GEOID','area','compact']],on='GEOID'); x['delta']=x.share_difference_pp
print('rows',len(df),'missing estimates',df[['center_developed_share_pct','all_touched_developed_share_pct']].isna().sum().to_dict())
print('means',df.center_developed_share_pct.mean(),df.all_touched_developed_share_pct.mean())
print('delta describe',x.delta.describe(percentiles=[.05,.25,.5,.75,.95]).to_dict(),'median_abs',x.delta.abs().median(),'p95abs',x.delta.abs().quantile(.95),'maxabs',x.delta.abs().max())
print('totals',df.center_valid_cells.sum(),df.all_touched_valid_cells.sum(),df.center_developed_cells.sum(),df.all_touched_developed_cells.sum(),'added cells',df.all_touched_valid_cells.sum()-df.center_valid_cells.sum())
for name,sel in [('smallest quartile',x.area<=x.area.quantile(.25)),('least compact quartile',x.compact<=x.compact.quantile(.25))]:
 z=x[sel]; print(name,'n',len(z),'area median km2',z.area.median()/1e6,'compact median',z.compact.median(),'center median',z.center_developed_share_pct.median(),'all median',z.all_touched_developed_share_pct.median(),'absdelta median/p95/max',z.delta.abs().median(),z.delta.abs().quantile(.95),z.delta.abs().max(),'center cells median',z.center_valid_cells.median())
print('top deltas\n',x.loc[x.delta.abs().nlargest(5).index,['GEOID','ALAND_m2','center_valid_cells','all_touched_valid_cells','center_developed_share_pct','all_touched_developed_share_pct','share_difference_pp','area','compact']].to_string(index=False))