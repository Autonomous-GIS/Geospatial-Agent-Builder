import geopandas as gpd, pandas as pd, numpy as np, math, os, json
from pathlib import Path
from pyproj import Geod
from scipy.stats import spearmanr, kendalltau
p=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'; ws=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(p)
f=g[g['STATEFP'].astype(str).str.zfill(2)=='12'].copy().sort_values('GEOID').reset_index(drop=True)
# baseline source tests
assert len(f)==67 and f.GEOID.is_unique and f.geometry.notna().all() and (~f.geometry.is_empty).all() and f.geometry.is_valid.all()
assert set(f.geom_type).issubset({'Polygon','MultiPolygon'})
proj=f.to_crs('EPSG:3086')
altproj=f.to_crs('EPSG:5070')
def si(geom): return geom.length/(4*math.sqrt(geom.area)) if geom.area>0 else np.nan
def elong(geom):
 r=geom.minimum_rotated_rectangle
 if r.geom_type!='Polygon' or r.area<=0: return np.nan
 c=list(r.exterior.coords)
 sides=[math.hypot(c[i+1][0]-c[i][0],c[i+1][1]-c[i][1]) for i in range(4)]
 return max(sides)/min(sides) if min(sides)>0 else np.nan
vals=pd.DataFrame({'GEOID':f.GEOID,'NAME':f.NAME,'STATEFP':f.STATEFP,'COUNTYFP':f.COUNTYFP,'LSAD':f.LSAD,'CENSUSAREA_sqmi':f.CENSUSAREA,
 'component_count':[len(x.geoms) if x.geom_type=='MultiPolygon' else 1 for x in f.geometry]})
scenarios={}
for label,geoms in [('si_3086',[x for x in proj.geometry]),('si_5070',[x for x in altproj.geometry])]:
 scores=np.array([si(x) for x in geoms]); scenarios[label]=scores
 vals[label+'_score']=scores
 vals[label+'_rank']=pd.Series(scores).rank(ascending=False,method='min').astype(int)
# geodesic area and perimeter using WGS84
geod=Geod(ellps='WGS84')
geodscores=[]; geodareas=[]; geodperims=[]
for geom in f.geometry:
 a,p=geod.geometry_area_perimeter(geom)
 a=abs(a); p=abs(p)
 geodareas.append(a); geodperims.append(p); geodscores.append(p/(4*math.sqrt(a)) if a>0 else np.nan)
scenarios['si_geodesic']=np.array(geodscores); vals['si_geodesic_score']=geodscores; vals['si_geodesic_rank']=pd.Series(geodscores).rank(ascending=False,method='min').astype(int)
vals['area_km2_3086']=proj.geometry.area/1e6
vals['perimeter_km_3086']=proj.geometry.length/1000
vals['elongation_3086']= [elong(x) for x in proj.geometry]
vals['elongation_rank']=vals.elongation_3086.rank(ascending=False,method='min').astype(int)
vals['circular_compactness_3086']=4*math.pi*proj.geometry.area/(proj.geometry.length**2)
for tol,name in [(500,'si_simplify500m'),(2000,'si_simplify2000m')]:
 simp=[x.simplify(tol,preserve_topology=True) for x in proj.geometry]
 scores=np.array([si(x) for x in simp]); scenarios[name]=scores
 vals[name+'_score']=scores; vals[name+'_rank']=pd.Series(scores).rank(ascending=False,method='min').astype(int)
# P/A diagnostic, size-confounded
vals['perimeter_area_km_inv']=proj.geometry.length/proj.geometry.area*1000
vals['perimeter_area_rank']=vals.perimeter_area_km_inv.rank(ascending=False,method='min').astype(int)
core=list(scenarios.keys())
rank_cols=[x+'_rank' for x in core]
vals['screen_rank_min']=vals[rank_cols].min(axis=1).astype(int)
vals['screen_rank_max']=vals[rank_cols].max(axis=1).astype(int)
vals['screen_rank_range']=vals.screen_rank_max-vals.screen_rank_min
vals['top10_count_of_5']=sum((vals[c]<=10).astype(int) for c in rank_cols)
print('scenarios',core)
print(vals[['GEOID','NAME']+rank_cols+['screen_rank_range','top10_count_of_5','elongation_rank','perimeter_area_rank']].sort_values('si_3086_rank').head(20).to_string(index=False))
base=vals['si_3086_rank']
for lab in core[1:]:
 print(lab,'rho',spearmanr(base,vals[lab+'_rank']).statistic,'tau',kendalltau(base,vals[lab+'_rank']).statistic,'top10 overlap',len(set(vals.loc[base<=10,'GEOID'])&set(vals.loc[vals[lab+'_rank']<=10,'GEOID'])))
print('elong correlation',spearmanr(base,vals.elongation_rank).statistic,'P/A correlation',spearmanr(base,vals.perimeter_area_rank).statistic)
print('summary score',vals.si_3086_score.describe().to_dict(),'elong',vals.elongation_3086.describe().to_dict())
