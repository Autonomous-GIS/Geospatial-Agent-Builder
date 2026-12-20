import os, warnings, numpy as np, pandas as pd, geopandas as gpd
from shapely.ops import unary_union
from scipy.stats import pearsonr, spearmanr
from libpysal.weights import Queen
from esda import Moran
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
tracts=gpd.read_file(root+'/tracts_pa.gpkg'); roads=gpd.read_file(root+'/roads_pa.gpkg')
acs=pd.read_csv(root+'/acs_pa.csv',dtype={'GEOID':str})
tracts['GEOID']=tracts.GEOID.astype(str)
county=tracts[(tracts.STATEFP.astype(str)=='42')&(tracts.COUNTYFP.astype(str)=='027')].copy().sort_values('GEOID').reset_index(drop=True)
ac=acs[acs.GEOID.isin(county.GEOID)].copy()
assert len(county)==len(ac)==41 and county.GEOID.is_unique and ac.GEOID.is_unique
assert county.geometry.is_valid.all() and ac.total_population_est.notna().all()
crs='EPSG:26918'; ct=county.to_crs(crs)
county_geom=ct.geometry.union_all(); xmin,ymin,xmax,ymax=county_geom.bounds
rb=roads.to_crs(crs); rsel=rb.cx[xmin:xmax,ymin:ymax]
rsel=rsel[rsel.geometry.intersects(county_geom)]
network=unary_union(list(rsel.geometry))
ct['road_length_km']=[network.intersection(g).length/1000 for g in ct.geometry]
ct['land_area_km2']=ct.ALAND.astype(float)/1e6
popdict=ac.set_index('GEOID').total_population_est.to_dict()
ct['population_est']=ct.GEOID.map(popdict).astype(float)
ct['population_density_per_km2']=ct.population_est/ct.land_area_km2
ct['road_density_km_per_km2']=ct.road_length_km/ct.land_area_km2
x=ct.road_density_km_per_km2.to_numpy(); y=ct.population_density_per_km2.to_numpy(); n=len(ct)
print('n',n,'ACS miss',ct.population_est.isna().sum(),'valid geom',ct.geometry.is_valid.all())
print('network length total tract intersections',ct.road_length_km.sum(),'county union length',network.intersection(county_geom).length/1000)
print('same-tract',pearsonr(x,y).statistic,spearmanr(x,y).statistic)
print('descriptives road',pd.Series(x).describe(percentiles=[.25,.5,.75]).to_dict())
print('descriptives pop',pd.Series(y).describe(percentiles=[.25,.5,.75]).to_dict())
print('road quintile? sorted rows')
print(ct[['GEOID','NAMELSAD','population_est','land_area_km2','road_density_km_per_km2','population_density_per_km2']].sort_values('population_density_per_km2').tail(5).to_string(index=False))
with warnings.catch_warnings():
 warnings.simplefilter('ignore'); w=Queen.from_dataframe(ct, ids=list(range(n)))
print('islands',w.islands,'components',w.n_components,'degrees',pd.Series(w.cardinalities).describe().to_dict())
w.transform='r'
seed=202503; permutations=9999
np.random.seed(seed)
mroad=Moran(x,w,permutations=permutations)
np.random.seed(seed)	mpop=Moran(y,w,permutations=permutations)
print('moran road',mroad.I,mroad.EI,mroad.p_sim,'pop',mpop.I,mpop.EI,mpop.p_sim)
# Directional bivariate Moran with row-standardized queen weights, standard population z-scores.
W=w.sparse
zx=(x-x.mean())/x.std(ddof=0); zy=(y-y.mean())/y.std(ddof=0)
def bivar(a,b): return float(a @ (W @ b) / n)
obs_xy=bivar(zx,zy); obs_yx=bivar(zy,zx)
rng=np.random.default_rng(seed)
perms=np.empty((permutations,2))
for i in range(permutations):
 yp=rng.permutation(zy); xp=rng.permutation(zx)
 perms[i,0]=bivar(zx,yp); perms[i,1]=bivar(zy,xp)
def perm_stats(obs,vals):
 center=float(np.mean(vals))
 p=(1+np.sum(np.abs(vals-center)>=abs(obs-center)))/(len(vals)+1)
 return center,p,float(np.quantile(vals,.025)),float(np.quantile(vals,.975))
print('Biv road own/pop neigh',obs_xy,perm_stats(obs_xy,perms[:,0]))
print('Biv pop own/road neigh',obs_yx,perm_stats(obs_yx,perms[:,1]))
print('means',x.mean(),y.mean(),'median',np.median(x),np.median(y))
print('versions')
import geopandas, shapely, libpysal, esda
print(geopandas.__version__,shapely.__version__,libpysal.__version__,esda.__version__)