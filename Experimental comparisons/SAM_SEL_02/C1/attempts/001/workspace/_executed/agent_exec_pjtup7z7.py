import os, warnings, numpy as np, pandas as pd, geopandas as gpd
from shapely.ops import unary_union
from scipy.stats import pearsonr, spearmanr
from libpysal.weights import Queen
from esda import Moran
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
tracts=gpd.read_file(root+'/tracts_pa.gpkg')
roads=gpd.read_file(root+'/roads_pa.gpkg')
acs=pd.read_csv(root+'/acs_pa.csv',dtype={'GEOID':str})
# County filter; ensure county identifier is padded string
tracts['GEOID']=tracts.GEOID.astype(str)
county=tracts[(tracts.STATEFP.astype(str)=='42')&(tracts.COUNTYFP.astype(str)=='027')].copy()
county=county.sort_values('GEOID').reset_index(drop=True)
assert len(county)==41 and county.GEOID.is_unique
assert county.geometry.is_valid.all()
ac=acs[acs.GEOID.isin(county.GEOID)].copy()
assert len(ac)==len(county) and ac.GEOID.is_unique
assert ac.total_population_est.notna().all()
# Use projected CRS (UTM 18N) for length; input geometry is lon/lat.
crs='EPSG:26918'
ct=county.to_crs(crs)
# Make physical footprint unique where source line records overlap exactly/coincidentally.
# Select lines geographically by county bounding box, then clip the union to the county tract footprint.
rb=roads.to_crs(crs)
tract_union=ct.geometry.union_all()
# bbox subset then actual intersects county boundary
xmin,ymin,xmax,ymax=tract_union.bounds
rsel=rb.cx[xmin:xmax,ymin:ymax].copy()
rsel=rsel[rsel.geometry.intersects(tract_union)]
line_union=unary_union(list(rsel.geometry))
print('roads all candidate',len(rsel),'records; geom types union',line_union.geom_type)
# Intersect union with each polygon and extract summed linear length.
length_m=[]
for geom in ct.geometry:
    inter=line_union.intersection(geom)
    length_m.append(inter.length)
ct['road_km']=np.asarray(length_m)/1000
ct['land_area_km2']=ct['ALAND'].astype(float)/1e6
ct['population_est']=ct.GEOID.map(ac.set_index('GEOID').total_population_est).astype(float)
ct['pop_density_per_km2']=ct.population_est/ct.land_area_km2
ct['road_km_per_km2']=ct.road_km/ct.land_area_km2
assert np.isfinite(ct[['road_km','land_area_km2','population_est','pop_density_per_km2','road_km_per_km2']]).all().all()
assert (ct.road_km>=0).all() and (ct.land_area_km2>0).all()
print('tract valid',ct.geometry.is_valid.all(), 'road zero',sum(ct.road_km==0),'total roads km',ct.road_km.sum())
# summary assoc
x=ct.road_km_per_km2.to_numpy(); y=ct.pop_density_per_km2.to_numpy()
print('pearson',pearsonr(x,y))
print('spearman',spearmanr(x,y))
# queen weights, same tract order as data
with warnings.catch_warnings():
 warnings.simplefilter('ignore')
 w=Queen.from_dataframe(ct, ids=list(range(len(ct))))
print('w',w.n, len(w.islands),w.islands,w.n_components,'degree range',min(w.cardinalities.values()),max(w.cardinalities.values()))
w.transform='r'
# Global Moran diagnostics
m_x=Moran(x,w,permutations=9999,seed=202503)
m_y=Moran(y,w,permutations=9999,seed=202503)
print('Moran road',m_x.I,m_x.EI,m_x.p_sim,'pop',m_y.I,m_y.EI,m_y.p_sim)
