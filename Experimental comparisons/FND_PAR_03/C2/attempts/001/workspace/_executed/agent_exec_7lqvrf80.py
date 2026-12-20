# summarize scenario stability based on calculations recreated compactly
import geopandas as gpd,pandas as pd,numpy as np,math,os
from pathlib import Path
from pyproj import Geod
from scipy.stats import spearmanr,kendalltau
p=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'; f=gpd.read_file(p); f=f[f.STATEFP=='12'].sort_values('GEOID').reset_index(drop=True)
pr=f.to_crs(3086); p5070=f.to_crs(5070)
def si(x):return x.length/(4*math.sqrt(x.area))
sc={ 'EPSG:5070':[si(x) for x in p5070.geometry], 'WGS84 geodesic':[None]*len(f), '500m simplify':[si(x.simplify(500,preserve_topology=True)) for x in pr.geometry], '2km simplify':[si(x.simplify(2000,preserve_topology=True)) for x in pr.geometry]}
geod=Geod(ellps='WGS84');sc['WGS84 geodesic']=[abs((q:=geod.geometry_area_perimeter(g.geometry))[1])/(4*math.sqrt(abs(q[0]))) for g in f.geometry]
base=pd.Series([si(x) for x in pr.geometry]).rank(ascending=False,method='min')
br=base.astype(int)
for nm,s in sc.items():
 r=pd.Series(s).rank(ascending=False,method='min').astype(int)
 print(nm, 'rho',round(spearmanr(br,r).statistic,4),'tau',round(kendalltau(br,r).statistic,4),'top10',len(set(f.loc[br<=10,'GEOID'])&set(f.loc[r<=10,'GEOID'])),'max_abs_shift',int((r-br).abs().max()),'mean_abs_shift',round((r-br).abs().mean(),2))
# rankings with high rank spread over five scenario ranks
ranks=[br]
for s in sc.values():ranks.append(pd.Series(s).rank(ascending=False,method='min').astype(int))
rdf=pd.concat(ranks,axis=1); spread=rdf.max(axis=1)-rdf.min(axis=1)
print('largest spreads',pd.DataFrame({'name':f.NAME,'id':f.GEOID,'spread':spread,'baseline':br,'min':rdf.min(1),'max':rdf.max(1)}).sort_values(['spread','baseline'],ascending=[False,True]).head(12).to_string(index=False))
for r in [br,*[pd.Series(s).rank(ascending=False,method='min').astype(int) for s in sc.values()]]:
 print('top10',', '.join(f.loc[r<=10,'NAME'].tolist()))
