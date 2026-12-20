import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(w/'results.csv',dtype={'GEOID':str}); g=gpd.read_file(D/'tracts_wa.gpkg'); g=g[(g.STATEFP.astype(str)=='53')&(g.COUNTYFP.astype(str)=='033')].to_crs('EPSG:5070')
g['area_proj']=g.geometry.area; g['compact']=4*np.pi*g.geometry.area/(g.geometry.length**2)
x=df.merge(g[['GEOID','area_proj','compact']],on='GEOID');
print('zero diffs',sum(np.isclose(x.share_difference_pp,0)), 'abs >1 pp',sum(x.share_difference_pp.abs()>1),'abs >0.5',sum(x.share_difference_pp.abs()>0.5))
for label, s in [('areaQ1',x.area_proj<=x.area_proj.quantile(.25)),('compactQ1',x.compact<=x.compact.quantile(.25))]:
 z=x[s]; print(label, 'differences >1',sum(z.share_difference_pp.abs()>1),'median change',z.share_difference_pp.median(),'mean',z.share_difference_pp.mean(),'Q1 land area median sqkm',z.area_proj.median()/1e6)
print('min area',x.area_proj.min()/1e6,'its tract info',x.loc[x.area_proj.idxmin(),['GEOID','center_valid_cells','all_touched_valid_cells','center_developed_share_pct','all_touched_developed_share_pct','share_difference_pp','compact']].to_dict())
