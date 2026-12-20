# Continue independently reproducing summary and compute size-adjusted association
import os, warnings, numpy as np, pandas as pd, geopandas as gpd
from shapely.ops import unary_union
from scipy.stats import pearsonr, spearmanr
from libpysal.weights import Queen
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
tr=gpd.read_file(root+'/tracts_pa.gpkg'); rd=gpd.read_file(root+'/roads_pa.gpkg'); acs=pd.read_csv(root+'/acs_pa.csv',dtype={'GEOID':str})
tr['GEOID']=tr.GEOID.astype(str); c=tr[(tr.STATEFP.astype(str)=='42')&(tr.COUNTYFP.astype(str)=='027')].sort_values('GEOID').reset_index(drop=True)
a=acs[acs.GEOID.isin(c.GEOID)].set_index('GEOID')
ct=c.to_crs('EPSG:26918'); g=ct.geometry.union_all(); bounds=g.bounds
r=rd.to_crs('EPSG:26918'); r=r.cx[bounds[0]:bounds[2],bounds[1]:bounds[3]]; r=r[r.geometry.intersects(g)]; u=unary_union(list(r.geometry))
ct['road_length_km']=[u.intersection(x).length/1000 for x in ct.geometry]
ct['area_km2']=ct.ALAND.astype(float)/1e6; ct['pop']=ct.GEOID.map(a.total_population_est)
ct['rdens']=ct.road_length_km/ct.area_km2; ct['pdens']=ct['pop']/ct.area_km2
la=np.log(ct.area_km2); lr=np.log(ct.road_length_km); lp=np.log(ct['pop'])
def residual(v,c):
 return v - np.polyval(np.polyfit(c,v,1),c)
part=pearsonr(residual(lr,la),residual(lp,la)).statistic
print('partial log r controlling area',part)
print('log length/pop direct r',pearsonr(lr,lp).statistic,'log density pearson',pearsonr(np.log(ct.rdens),np.log(ct.pdens)).statistic)
print('raw area/pop',pearsonr(ct.area_km2,ct['pop']).statistic,'area/roadlength',pearsonr(ct.area_km2,ct.road_length_km).statistic)
print('roads sum adj dup',ct.road_length_km.sum(),u.intersection(g).length/1000)
print('with min max etc for output')