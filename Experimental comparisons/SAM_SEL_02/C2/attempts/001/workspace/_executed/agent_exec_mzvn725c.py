import geopandas as gpd, pandas as pd, numpy as np, os, json, time
from pathlib import Path
from libpysal.weights import Queen
from esda import Moran, Moran_BV
from scipy.stats import pearsonr, spearmanr
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(exist_ok=True,parents=True)
# load Centre tracts and corresponding ACS records
tracts=gpd.read_file(base/'tracts_pa.gpkg',where="STATEFP = '42' AND COUNTYFP = '027'")
acs=pd.read_csv(base/'acs_pa.csv',dtype={'GEOID':str})
acs=acs[acs.GEOID.str.startswith('42027')].copy()
tracts['GEOID']=tracts.GEOID.astype(str)
assert tracts.GEOID.is_unique and acs.GEOID.is_unique
assert set(tracts.GEOID)==set(acs.GEOID)
# filter roads by county-geography tag; project all metric operations to local UTM 18N
roads=gpd.read_file(base/'roads_pa.gpkg',where="county_geoid = '42027'")
tracts=tracts.sort_values('GEOID').reset_index(drop=True)
roads=roads.to_crs('EPSG:26918'); trp=tracts.to_crs('EPSG:26918')
# spatial-index-assisted exact intersections; sum lineal length inside each tract
sidx=roads.sindex
length_m=[]; n_intersect=[]
for geom in trp.geometry:
    candidates=np.asarray(list(sidx.query(geom, predicate='intersects')),dtype=int)
    total=0.0; n=0
    for idx in candidates:
        inter=roads.geometry.iloc[idx].intersection(geom)
        if not inter.is_empty:
            # include lineal components only; point touches add zero length
            total += inter.length
            if inter.length>0: n+=1
    length_m.append(total); n_intersect.append(n)
tracts['road_length_km']=np.array(length_m)/1000
tracts['road_segments_intersecting']=n_intersect
out=tracts.drop(columns='geometry').merge(acs[['GEOID','NAME','total_population_est']],on='GEOID',how='left',validate='one_to_one')
out['land_area_km2']=out['ALAND']/1e6
out['population_density_per_km2']=out['total_population_est']/out['land_area_km2']
out['road_concentration_km_per_km2']=out['road_length_km']/out['land_area_km2']
print('n',len(out),'road metric class counts',roads.MTFCC.value_counts().to_dict())
print('data stats')
for c in ['total_population_est','land_area_km2','population_density_per_km2','road_length_km','road_concentration_km_per_km2']:
 print(c,'min/median/max',out[c].min(),out[c].median(),out[c].max())
print('roads intersecting range',min(n_intersect),max(n_intersect),'sum len',sum(length_m)/1000)
print('basic corr',pearsonr(out.road_concentration_km_per_km2,out.population_density_per_km2),spearmanr(out.road_concentration_km_per_km2,out.population_density_per_km2))
# Queen contiguity on same tract ordering
w=Queen.from_dataframe(tracts,ids=tracts.GEOID.tolist(),use_index=False)
print('weights',w.n,'islands',w.islands,'components',w.n_components,'degree min/med/max',min(w.cardinalities.values()),np.median(list(w.cardinalities.values())),max(w.cardinalities.values()))
print('idsmatch',list(w.id_order)==tracts.GEOID.tolist(),'symmetric',all(i in w.neighbors[j] for i,ns in w.neighbors.items() for j in ns))
w.transform='r'; print('sum',w.s0)
# seeded permutations
np.random.seed(202503)
mi_road=Moran(out.road_concentration_km_per_km2.to_numpy(),w,permutations=9999)
np.random.seed(202504)
mi_pop=Moran(out.population_density_per_km2.to_numpy(),w,permutations=9999)
np.random.seed(202505)
bv_rp=Moran_BV(out.road_concentration_km_per_km2.to_numpy(),out.population_density_per_km2.to_numpy(),w,permutations=9999)
np.random.seed(202506)
bv_pr=Moran_BV(out.population_density_per_km2.to_numpy(),out.road_concentration_km_per_km2.to_numpy(),w,permutations=9999)
for key,s in [('Moran roads',mi_road),('Moran pop',mi_pop),('BV roads focal, neighbor pop',bv_rp),('BV pop focal, neighbor roads',bv_pr)]:
 print(key,'I',s.I,'EI',getattr(s,'EI',None),'p_sim',s.p_sim,'sim avg',np.mean(s.sim))
