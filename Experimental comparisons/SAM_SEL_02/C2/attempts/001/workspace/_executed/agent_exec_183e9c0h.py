import geopandas as gpd,pandas as pd,numpy as np,os,json,sys,scipy,esda,libpysal
from pathlib import Path
from libpysal.weights import Queen,Rook
from esda import Moran,Moran_BV
from scipy.stats import pearsonr,spearmanr
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(exist_ok=True,parents=True)
# Inputs and exact support
tracts0=gpd.read_file(base/'tracts_pa.gpkg',where="STATEFP = '42' AND COUNTYFP = '027'")
tracts=tracts0.sort_values('GEOID').reset_index(drop=True)
acs=pd.read_csv(base/'acs_pa.csv',dtype={'GEOID':str})
acs=acs[acs.GEOID.str.startswith('42027')].copy()
tracts['GEOID']=tracts.GEOID.astype(str)
assert len(tracts)==41 and len(acs)==41 and tracts.GEOID.is_unique and acs.GEOID.is_unique
assert set(tracts.GEOID)==set(acs.GEOID)
assert tracts.geometry.notna().all() and tracts.geometry.is_valid.all()
roads0=gpd.read_file(base/'roads_pa.gpkg',where="county_geoid = '42027'")
assert roads0.geometry.notna().all() and roads0.geometry.is_valid.all() and roads0.LINEARID.is_unique
roads=roads0.to_crs('EPSG:26918'); trp=tracts.to_crs('EPSG:26918')

def clip_lengths(road_gdf):
 sidx=road_gdf.sindex; lengths=[]; cnt=[]
 for geom in trp.geometry:
  ix=np.asarray(list(sidx.query(geom,predicate='intersects')),dtype=int)
  inter_len=[]; n=0
  for i in ix:
   g=road_gdf.geometry.iloc[i].intersection(geom)
   if not g.is_empty and g.length>0:
    inter_len.append(g.length); n+=1
  lengths.append(sum(inter_len)); cnt.append(n)
 return np.asarray(lengths,float),np.asarray(cnt,int)
all_m,nseg=clip_lengths(roads)
without_walk_m,_=clip_lengths(roads[roads.MTFCC!='S1710'])
# Join attributes in stable GEOID order
out=tracts.drop(columns='geometry').merge(acs[['GEOID','NAME','total_population_est']],on='GEOID',how='left',validate='one_to_one')
out['land_area_km2']=out.ALAND/1e6
out['road_length_km']=all_m/1000
out['road_concentration_km_per_km2']=out.road_length_km/out.land_area_km2
out['population_density_per_km2']=out.total_population_est/out.land_area_km2
out['road_length_km_excl_S1710']=without_walk_m/1000
out['road_concentration_km_per_km2_excl_S1710']=out.road_length_km_excl_S1710/out.land_area_km2
out['road_source_features_intersecting']=nseg
# convenient mapped point coords (centroid in a suitable projected CRS then WGS84)
cent=trp.geometry.centroid.to_crs('EPSG:4326')
out['centroid_lon']=cent.x; out['centroid_lat']=cent.y
# enforce finiteness and full coverage
num=['total_population_est','land_area_km2','road_length_km','road_concentration_km_per_km2','population_density_per_km2']
assert out[num].notna().all().all() and np.isfinite(out[num].to_numpy()).all()
assert (out.land_area_km2>0).all() and (out.road_length_km>0).all()
# correlations in same tract
rd=out.road_concentration_km_per_km2.to_numpy(); pdens=out.population_density_per_km2.to_numpy()
pear=pearsonr(rd,pdens); spear=spearmanr(rd,pdens); logpear=pearsonr(np.log(rd),np.log(pdens))
# adjacency and global association stats; input rows align to weight IDs
wq=Queen.from_dataframe(tracts,ids=tracts.GEOID.tolist(),use_index=False)
assert list(wq.id_order)==tracts.GEOID.tolist()
wq.transform='r'
np.random.seed(202503); mroad=Moran(rd,wq,permutations=9999)
np.random.seed(202504); mpop=Moran(pdens,wq,permutations=9999)
np.random.seed(202505); bvrp=Moran_BV(rd,pdens,wq,permutations=9999)
np.random.seed(202506); bvpr=Moran_BV(pdens,rd,wq,permutations=9999)
wr=Rook.from_dataframe(tracts,ids=tracts.GEOID.tolist(),use_index=False); wr.transform='r'
np.random.seed(202510); brp=Moran_BV(rd,pdens,wr,permutations=9999)
np.random.seed(202511); bpr=Moran_BV(pdens,rd,wr,permutations=9999)
# CSV order and fields
cols=['GEOID','NAME','total_population_est','ALAND','land_area_km2','population_density_per_km2','road_length_km','road_concentration_km_per_km2','road_source_features_intersecting','road_length_km_excl_S1710','road_concentration_km_per_km2_excl_S1710','centroid_lon','centroid_lat']
out[cols].to_csv(ws/'tract_roads_population.csv',index=False,float_format='%.8f')
# Display maxima / range check
print('top road density')
print(out.nlargest(5,'road_concentration_km_per_km2')[['GEOID','NAME','road_concentration_km_per_km2','population_density_per_km2']].to_string(index=False))
print('top pop density')
print(out.nlargest(5,'population_density_per_km2')[['GEOID','NAME','road_concentration_km_per_km2','population_density_per_km2']].to_string(index=False))
print('checks',{'n':len(out),'valid_polygons':int(tracts.geometry.is_valid.sum()),'unique_tracts':tracts.GEOID.nunique(),'roads':len(roads),'unique_roads':roads.LINEARID.nunique(),'roads_by_mtfcc':roads.MTFCC.value_counts().sort_index().to_dict(),'queen_islands':wq.islands,'queen_components':wq.n_components,'rook_islands':wr.islands,'rook_components':wr.n_components,'queen_symmetric':all(i in wq.neighbors[j] for i,ns in wq.neighbors.items() for j in ns),'road_km':float(all_m.sum()/1000),'nonS1710_km':float(without_walk_m.sum()/1000),'S1710_share_pct':float((all_m.sum()-without_walk_m.sum())/all_m.sum()*100),'csv_bytes':(ws/'tract_roads_population.csv').stat().st_size})
print('correlations',{'pearson_r':pear.statistic,'pearson_p':pear.pvalue,'spearman_rho':spear.statistic,'spearman_p':spear.pvalue,'log_pearson_r':logpear.statistic,'log_pearson_p':logpear.pvalue})
for name,s in [('Moran road',mroad),('Moran pop',mpop),('BV Queen road->neighbor pop',bvrp),('BV Queen pop->neighbor road',bvpr),('BV Rook road->neighbor pop',brp),('BV Rook pop->neighbor road',bpr)]:
 print(name,{'I':float(s.I),'p_sim':float(s.p_sim),'expected':getattr(s,'EI',None),'sim_mean':float(np.mean(s.sim))})