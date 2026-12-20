import geopandas as gpd, pandas as pd, numpy as np, os, json, warnings
from libpysal.weights import Queen, Rook
from scipy.sparse.csgraph import connected_components
from esda.moran import Moran_Local
from statsmodels.stats.multitest import multipletests
from collections import Counter

inp=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
G=gpd.read_file(os.path.join(inp,'tracts_wa.gpkg'))
G['GEOID']=G['GEOID'].astype(str)
A=pd.read_csv(os.path.join(inp,'acs_wa.csv'),dtype={'GEOID':str})
K=G.loc[G['COUNTYFP'].astype(str).str.zfill(3)=='033'].copy()
K=K.merge(A[['GEOID','total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']],on='GEOID',how='left',validate='one_to_one')
K['poverty_rate']=K['below_poverty_est']/K['poverty_universe_est']
D=K.loc[K['poverty_universe_est']>0].copy().sort_values('GEOID').reset_index(drop=True)
assert len(K)==495 and len(D)==494 and K[['total_population_est','poverty_universe_est','below_poverty_est']].isna().sum().sum()==0
assert (D.below_poverty_est<=D.poverty_universe_est).all()
y=D.poverty_rate.to_numpy(dtype=float); n=len(y)
# Primary Queen-contiguity weights, with undefined-rate tract excluded, row standardization
with warnings.catch_warnings():
 warnings.simplefilter('ignore')
 wq=Queen.from_dataframe(D,ids='GEOID'); wq.transform='r'
# Build custom global randomization summaries (preserve observed values, permute over locations)
def global_stat(w,y):
 W=w.sparse.tocsr(); n=len(y); z=y-y.mean(); S0=float(np.asarray(W.sum()).item())
 return float(n/S0*(z @ (W@z))/(z@z))
I_q=global_stat(wq,y)
B=9999; seed_global=7312025; rng=np.random.default_rng(seed_global)
# Primary null distribution
Wq=wq.sparse.tocsr(); z=y-y.mean(); S0q=float(np.asarray(Wq.sum()).item())
simq=np.empty(B)
for b in range(B):
 zp=rng.permutation(z); simq[b]=n/S0q*(zp @ (Wq@zp))/(zp@zp)
expected=-1/(n-1)
p_up_q=(1+int(np.sum(simq>=I_q)))/(B+1)
p_two_q=(1+int(np.sum(np.abs(simq-expected)>=abs(I_q-expected))))/(B+1)
# Sensitivity: rook contiguity, same eligible tracts and simulation approach
with warnings.catch_warnings():
 warnings.simplefilter('ignore')
 wr=Rook.from_dataframe(D,ids='GEOID'); wr.transform='r'
I_r=global_stat(wr,y); Wr=wr.sparse.tocsr(); S0r=float(np.asarray(Wr.sum()).item())
simr=np.empty(B)
for b in range(B):
 zp=rng.permutation(z); simr[b]=n/S0r*(zp @ (Wr@zp))/(zp@zp)
p_up_r=(1+int(np.sum(simr>=I_r)))/(B+1)
p_two_r=(1+int(np.sum(np.abs(simr-expected)>=abs(I_r-expected))))/(B+1)
# Queen components after omitting undefined-rate tract
ncomp, comp=connected_components(Wq,directed=False)
comp_sizes=sorted(np.bincount(comp).tolist(),reverse=True)
# Local Moran's I, conditional permutation, BH correction across 494 local tests
with warnings.catch_warnings():
 warnings.simplefilter('ignore')
 lm=Moran_Local(y,wq,transformation='r',permutations=9999,seed=4207,n_jobs=1)
local_q=np.asarray(multipletests(lm.p_sim,method='fdr_bh')[1])
quadrant={1:'high-high',2:'low-high',3:'low-low',4:'high-low'}
labels=np.array([quadrant[int(q)] for q in lm.q],dtype=object)
sig=local_q<0.05
cluster_labels=np.array([labels[i] if sig[i] else 'not_significant_after_BH' for i in range(n)],dtype=object)
cluster_counts=Counter(labels[i] for i in range(n) if sig[i])
# Spatial context for each included tract
lag=np.asarray(Wq@y).ravel()
ctx=pd.DataFrame({
 'GEOID':D.GEOID,
 'tract_name':D['NAMELSAD'],
 'county':'King',
 'poverty_universe_est':D.poverty_universe_est,
 'below_poverty_est':D.below_poverty_est,
 'total_population_est':D.total_population_est,
 'poverty_rate_pct':y*100,
 'queen_neighbors_n':[len(wq.neighbors[g]) for g in D.GEOID],
 'queen_lag_poverty_rate_pct':lag*100,
 'queen_component':comp+1,
 'local_morans_i':lm.Is,
 'local_p_sim':lm.p_sim,
 'local_p_fdr_bh':local_q,
 'local_quadrant':labels,
 'local_cluster_fdr05':cluster_labels,
 'included_primary_analysis':True,
 'exclusion_reason':''
})
# Include the single tract where the poverty denominator is zero, as a transparent null-rate row.
excluded=K.loc[K.poverty_universe_est==0].copy()
assert len(excluded)==1
ex=pd.DataFrame([{
 'GEOID':excluded.iloc[0].GEOID,'tract_name':excluded.iloc[0].NAMELSAD,'county':'King',
 'poverty_universe_est':excluded.iloc[0].poverty_universe_est,
 'below_poverty_est':excluded.iloc[0].below_poverty_est,
 'total_population_est':excluded.iloc[0].total_population_est,
 'poverty_rate_pct':np.nan,'queen_neighbors_n':np.nan,'queen_lag_poverty_rate_pct':np.nan,
 'queen_component':np.nan,'local_morans_i':np.nan,'local_p_sim':np.nan,'local_p_fdr_bh':np.nan,
 'local_quadrant':'not_tested','local_cluster_fdr05':'not_tested',
 'included_primary_analysis':False,'exclusion_reason':'poverty_universe_est is zero; poverty rate undefined'
}])
ctx=pd.concat([ctx,ex],ignore_index=True).sort_values('GEOID')
# Add Census internal-point coordinates directly from supplied geometry attributes
coord=K[['GEOID','INTPTLAT','INTPTLON']].copy()
ctx=ctx.merge(coord,on='GEOID',how='left',validate='one_to_one')
ctx=ctx[['GEOID','tract_name','county','INTPTLAT','INTPTLON','total_population_est','poverty_universe_est','below_poverty_est','poverty_rate_pct','queen_neighbors_n','queen_lag_poverty_rate_pct','queen_component','local_morans_i','local_p_sim','local_p_fdr_bh','local_quadrant','local_cluster_fdr05','included_primary_analysis','exclusion_reason']]
ctx.to_csv(os.path.join(out,'tract_spatial_context.csv'),index=False,float_format='%.8g')
# Summarize local discoveries, tract IDs in GEOID order
local_discoveries=[]
for i in np.where(sig)[0]:
 local_discoveries.append({'GEOID':D.iloc[i].GEOID,'tract_name':D.iloc[i].NAMELSAD,'quadrant':labels[i],
                           'poverty_rate_pct':round(float(y[i]*100),4),'local_morans_i':round(float(lm.Is[i]),6),
                           'permutation_p':float(lm.p_sim[i]),'bh_adjusted_p':float(local_q[i])})
res={
 'title':'Spatial clustering of estimated tract poverty rates in King County, Washington',
 'assessment':'Estimated poverty rates show strong positive geographic clustering beyond the tract-label permutation null; this conclusion is robust to rook-contiguity sensitivity analysis.',
 'data':{
  'inputs':['acs_wa.csv','tracts_wa.gpkg (layer: tracts)'],
  'selection':'King County, Washington (county FIPS 033); matched on 11-digit tract GEOID.',
  'king_count_tracts':int(len(K)),'matched_tracts':int(len(K)), 'valid_rate_tracts':int(n),
  'excluded_tracts':int(len(excluded)), 'excluded_GEOID':excluded.iloc[0].GEOID,
  'exclusion_reason':'poverty_universe_est equals zero, so the ratio below_poverty_est / poverty_universe_est is undefined.',
  'rate_definition':'100 * below_poverty_est / poverty_universe_est; tract-level point estimates.',
  'data_vintage_and_sampling_errors':'The supplied files do not identify an ACS vintage or provide sampling errors / margins of error; see methods.md.'
 },
 'descriptive_statistics':{
  'valid_tracts_n':n,
  'unweighted_mean_tract_rate_pct':float(y.mean()*100),
  'median_tract_rate_pct':float(np.median(y)*100),
  'county_pooled_rate_pct':float(D.below_poverty_est.sum()/D.poverty_universe_est.sum()*100),
  'pooled_estimated_below_poverty':float(D.below_poverty_est.sum()),
  'pooled_estimated_poverty_universe':float(D.poverty_universe_est.sum()),
  'minimum_tract_rate_pct':float(y.min()*100),'maximum_tract_rate_pct':float(y.max()*100)
 },
 'primary_global_test':{
  'statistic':'Global Moran I', 'weights':'Queen contiguity, row-standardized',
  'eligible_n':n,'undirected_neighbor_pairs':int(sum(map(len,wq.neighbors.values()))//2),
  'connected_components':int(ncomp),'component_sizes_descending':comp_sizes,
  'observed_moran_I':I_q,'permutation_null_expected_I':expected,
  'permutation_null_mean':float(simq.mean()),'permutation_null_sd':float(simq.std(ddof=1)),
  'permutation_z_from_simulated_null':float((I_q-simq.mean())/simq.std(ddof=1)),
  'permutations':B,'random_seed':seed_global,
  'one_sided_upper_tail_p_plus_one':p_up_q,'two_sided_centered_p_plus_one':p_two_q,
  'interpretation':'Strong positive spatial autocorrelation: similar poverty-rate estimates are more spatially adjacent than expected under random reassignment of the observed rates among the 494 eligible tract geometries.'
 },
 'sensitivity_rook_contiguity':{
  'weights':'Rook contiguity, row-standardized','eligible_n':n,
  'undirected_neighbor_pairs':int(sum(map(len,wr.neighbors.values()))//2),
  'observed_moran_I':I_r,'permutation_null_expected_I':expected,
  'permutations':B,'one_sided_upper_tail_p_plus_one':p_up_r,'two_sided_centered_p_plus_one':p_two_r,
  'interpretation':'Positive clustering remains very strong under edge-sharing-only adjacency.'
 },
 'local_exploratory_results':{
  'method':'Local Moran I with 9,999 conditional permutations per tract; Benjamini-Hochberg correction over 494 local tests at q < 0.05.',
  'significant_tracts_fdr05':int(sig.sum()),
  'significant_quadrant_counts':dict(cluster_counts),
  'significant_tracts':local_discoveries,
  'caution':'Local clusters are exploratory follow-up, not substitutes for the prespecified global test; local inference is also based on point estimates and lacks ACS sampling-error propagation.'
 },
 'limitations':['Permutation inference treats the observed tract rates as exchangeable under the null and does not account for ACS sampling error.','Tract-level associations are ecological and do not establish individual-level relationships or causation.','The supplied files do not state the estimate vintage or include margins of error.','Queen and rook adjacency results depend on tract boundary topology; the zero-denominator tract is omitted from both analyses.']
}
with open(os.path.join(out,'king_spatial_pattern.json'),'w') as f: json.dump(res,f,indent=2,allow_nan=False)
print('wrote',out,'global',I_q,p_up_q,'rook',I_r,p_up_r,'local sig',sig.sum(),dict(cluster_counts),'csv rows',len(ctx))