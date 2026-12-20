# recompute in compact way to generate deliverables with metadata
import os, pandas as pd, geopandas as gpd, numpy as np
from libpysal.weights import Queen, KNN
from esda import Moran
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
acs=pd.read_csv(os.path.join(D,'acs_tx.csv'),dtype={'GEOID':str})
geo=gpd.read_file(os.path.join(D,'tracts_tx.gpkg')); geo['GEOID']=geo.GEOID.astype(str)
d=geo[(geo.STATEFP.astype(str).str.zfill(2)=='48')&(geo.COUNTYFP.astype(str).str.zfill(3)=='453')].merge(acs[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',validate='one_to_one')
d=d[(d.poverty_universe_est>0)&d.below_poverty_est.notna()].copy()
d['poverty_rate']=d.below_poverty_est/d.poverty_universe_est
ids=d.GEOID.tolist(); y=d.set_index('GEOID').loc[ids,'poverty_rate'].to_numpy()
q=Queen.from_dataframe(d,ids=ids); q.transform='R'
projected=d.to_crs('EPSG:26914'); c=projected.geometry.centroid
kn=KNN.from_array(np.column_stack([c.x,c.y]),k=8,ids=ids); kn.transform='R'
records=[]
for name,label,w in [('queen_contiguity','Queen: share any boundary point (edge or vertex)',q),('8_nearest_centroids','8 nearest tract centroids (projected EPSG:26914)',kn)]:
 np.random.seed(202501)
 m=Moran(y,w,transformation='r',permutations=9999,two_tailed=False)
 exceed=int(np.count_nonzero(m.sim>=m.I)); p=(exceed+1)/(9999+1)
 deg=np.array([len(w.neighbors[i]) for i in ids])
 records.append({'neighbor_definition':name,'definition_detail':label,'n_tracts':len(y),'weights_transformation':'row-standardized','mean_neighbors':float(deg.mean()),'min_neighbors':int(deg.min()),'max_neighbors':int(deg.max()),'morans_I':float(m.I),'expected_I_null':float(m.EI),'permutation_test':'upper-tail (positive spatial autocorrelation)','permutations':9999,'permutations_ge_observed':exceed,'permutation_p_add_one':p,'random_seed':202501})
out=os.path.join(W,'travis_clustering_robustness.csv'); pd.DataFrame(records).to_csv(out,index=False,float_format='%.8f')
print(out, pd.read_csv(out).to_string(index=False))