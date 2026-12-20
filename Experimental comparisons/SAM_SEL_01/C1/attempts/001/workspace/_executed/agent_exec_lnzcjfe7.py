import os, json, time
import numpy as np, pandas as pd, geopandas as gpd
from libpysal.weights import Queen, Rook
from esda import Moran, Moran_Local
from statsmodels.stats.multitest import multipletests
import esda, libpysal

root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
acs=pd.read_csv(os.path.join(root,'acs_wa.csv'), dtype={'GEOID':str})
gdf=gpd.read_file(os.path.join(root,'tracts_wa.gpkg'))
# Join exact tract GEOIDs, retaining all county tracts so the excluded zero-denominator tract is documented.
county=gdf.loc[gdf.GEOID.str.startswith('53033')].copy()
joined=county.merge(acs[['GEOID','NAME','poverty_universe_est','below_poverty_est','total_population_est']],on='GEOID',how='left',validate='one_to_one')
if len(joined)!=495 or joined[['poverty_universe_est','below_poverty_est']].isna().any().any():
    raise ValueError('Unexpected King County join or missing poverty values')
valid=joined.loc[joined.poverty_universe_est.gt(0)].copy().reset_index(drop=True)
valid['poverty_rate']=valid.below_poverty_est/valid.poverty_universe_est
if not np.isfinite(valid.poverty_rate).all(): raise ValueError('Nonfinite valid poverty rates')
y=valid.poverty_rate.to_numpy(dtype=float)

# Queen contiguity is the primary polygon neighborhood definition.
wq=Queen.from_dataframe(valid,silence_warnings=True,use_index=False)
wq.transform='R'
if wq.n != len(valid): raise ValueError('Weights/data alignment failure')
np.random.seed(20250308)
mq=Moran(y,wq,transformation='r',permutations=9999)
lm=Moran_Local(y,wq,transformation='r',permutations=9999,seed=20250308,n_jobs=1,keep_simulations=True)
# Per-tract standardized rate and standardized Queen spatial lag.
z=(y-y.mean())/y.std(ddof=0)
lag=np.asarray(wq.sparse @ z).ravel()
# Local Moran classes by the signs of z_i and its spatial lag.
classes=np.where(z>=0,np.where(lag>=0,'high-high','high-low'),np.where(lag>=0,'low-high','low-low'))
# BH-FDR across every included tract's local permutation pseudo-p-value.
reject,p_bh,_,_=multipletests(lm.p_sim,alpha=0.05,method='fdr_bh')
# Sanity check local statistic calculation is aligned with observations and weights.
if not np.allclose(lm.Is,z*lag,rtol=1e-8,atol=1e-8): raise ValueError('Local Moran statistic alignment check failed')

# Alternative sensitivity weights (Rook contiguity).
wr=Rook.from_dataframe(valid,silence_warnings=True,use_index=False)
wr.transform='R'
np.random.seed(20250308)
mr=Moran(y,wr,transformation='r',permutations=9999)

# Construct tract-keyed output, preserving the one undefined rate as an explicit excluded row.
context=joined[['GEOID','NAME','poverty_universe_est','below_poverty_est','total_population_est']].copy()
context=context.rename(columns={'NAME':'tract_name','poverty_universe_est':'poverty_universe_est','below_poverty_est':'below_poverty_est'})
context['poverty_rate']=np.nan
context['poverty_rate_percent']=np.nan
context['rate_zscore']=np.nan
context['queen_neighbor_count']=np.nan
context['queen_component']=np.nan
context['queen_neighbor_mean_rate']=np.nan
context['queen_neighbor_lag_z']=np.nan
context['local_moran_I']=np.nan
context['local_moran_p_sim_9999']=np.nan
context['local_moran_p_bh']=np.nan
context['local_pattern']=None
context['local_p_lt_0_05']=False
context['local_bh_fdr_lt_0_05']=False
context['analysis_status']='excluded_zero_poverty_universe'
# map row position to output by GEOID, stable after weights construction
for i,row in valid.iterrows():
    ix=context.index[context.GEOID.eq(row.GEOID)][0]
    context.loc[ix,'poverty_rate']=y[i]
    context.loc[ix,'poverty_rate_percent']=100*y[i]
    context.loc[ix,'rate_zscore']=z[i]
    context.loc[ix,'queen_neighbor_count']=wq.cardinalities[i]
    context.loc[ix,'queen_component']=int(wq.component_labels[i])
    # Row-standardized lag is the mean neighboring tract rate expressed in the source rate units.
    context.loc[ix,'queen_neighbor_mean_rate']=float(np.mean([y[j] for j in wq.neighbors[i]]))
    context.loc[ix,'queen_neighbor_lag_z']=lag[i]
    context.loc[ix,'local_moran_I']=float(lm.Is[i])
    context.loc[ix,'local_moran_p_sim_9999']=float(lm.p_sim[i])
    context.loc[ix,'local_moran_p_bh']=float(p_bh[i])
    context.loc[ix,'local_pattern']=str(classes[i])
    context.loc[ix,'local_p_lt_0_05']=bool(lm.p_sim[i] < .05)
    context.loc[ix,'local_bh_fdr_lt_0_05']=bool(reject[i])
    context.loc[ix,'analysis_status']='included'
context['queen_neighbor_count']=context.queen_neighbor_count.astype('Int64')
context['queen_component']=context.queen_component.astype('Int64')
context.to_csv(os.path.join(ws,'tract_spatial_context.csv'),index=False,float_format='%.10g')

counts={}
for cat in ['high-high','low-low','high-low','low-high']:
    mask=classes==cat
    counts[cat]={'tracts':int(mask.sum()),'p_sim_lt_0_05':int(np.sum(mask & (lm.p_sim<.05))), 'bh_fdr_lt_0_05':int(np.sum(mask & reject))}

result={
 'title':'King County, Washington tract poverty-rate spatial autocorrelation',
 'assessment':'Strong positive geographic clustering beyond the randomization null under both Queen and Rook contiguity weights.',
 'interpretation':'Tracts with similar estimated poverty rates tend to be neighbors more often than expected under spatial randomization of the observed tract rates. This is an association conditional on tract boundaries and the specified weights, not a causal finding.',
 'data':{
   'inputs':['tracts_wa.gpkg','acs_wa.csv'],
   'county':'King County, Washington','county_fips':'033','state_fips':'53',
   'tracts_in_geometry_and_acs_join':int(len(joined)),
   'tracts_analyzed':int(len(valid)),
   'tracts_excluded':int(len(joined)-len(valid)),
   'excluded_geoid':joined.loc[joined.poverty_universe_est.le(0),'GEOID'].astype(str).tolist(),
   'exclusion_reason':'poverty_universe_est is zero; below_poverty_est / poverty_universe_est is undefined.',
   'rate_definition':'below_poverty_est divided by poverty_universe_est; estimate treated as the tract poverty rate.',
   'rate_summary':{
      'unweighted_mean_rate':float(y.mean()),'unweighted_median_rate':float(np.median(y)),
      'population_in_poverty_universe_sum_est':int(valid.poverty_universe_est.sum()),
      'below_poverty_sum_est':int(valid.below_poverty_est.sum()),
      'pooled_rate_from_summed_estimates':float(valid.below_poverty_est.sum()/valid.poverty_universe_est.sum()),
      'min_rate':float(y.min()),'max_rate':float(y.max())
   },
   'source_vintage':'Not identified in the supplied input files; no estimate standard errors or margins of error were provided.'
 },
 'primary_global_test':{
   'statistic':'Global Moran I','weights':'Queen polygon contiguity (shared edge or vertex)','transformation':'row-standardized (R)',
   'n':int(wq.n),'islands':len(wq.islands),'connected_components':int(wq.n_components),
   'neighbor_count_min':int(min(wq.cardinalities.values())),'neighbor_count_median':float(np.median(list(wq.cardinalities.values()))),'neighbor_count_max':int(max(wq.cardinalities.values())),
   'observed_I':float(mq.I),'randomization_expected_I':float(mq.EI),'permutation_pseudo_p':float(mq.p_sim),
   'inference':'9999 random permutations of observed tract rates; global pseudo-p is the smaller permutation tail with +1 correction; minimum attainable p=0.0001.',
   'permutations':9999,'random_seed':20250308,'conclusion':'Observed Moran I is far above its randomization expectation and permutation p is at its minimum resolvable value (p <= 0.0001).'
 },
 'sensitivity_global_test':{
   'statistic':'Global Moran I','weights':'Rook polygon contiguity (shared edge only)','transformation':'row-standardized (R)',
   'n':int(wr.n),'islands':len(wr.islands),'connected_components':int(wr.n_components),
   'observed_I':float(mr.I),'randomization_expected_I':float(mr.EI),'permutation_pseudo_p':float(mr.p_sim),
   'inference':'9999 random permutations; +1 corrected smaller-tail pseudo-p; minimum attainable p=0.0001.',
   'permutations':9999,'random_seed':20250308,
   'interpretation':'The positive global clustering conclusion is robust to requiring shared edges instead of shared edges or vertices.'
 },
 'local_exploration':{
   'statistic':'Local Moran I (LISA)','weights':'Queen contiguity, row-standardized','permutations':9999,'random_seed':20250308,
   'p_value':'Local conditional-randomization permutation pseudo-p (two-tail smaller-tail convention, +1 correction; minimum 0.0001).',
   'multiple_testing':'Benjamini-Hochberg false-discovery-rate adjustment across the 494 included tracts; alpha=0.05. Local patterns are sign-based quadrants; statistical significance is reported separately.',
   'pattern_counts':counts,
   'tracts_with_unadjusted_p_below_0_05':int(np.sum(lm.p_sim<.05)),
   'tracts_significant_after_bh_fdr_0_05':int(np.sum(reject)),
   'caution':'Local results are exploratory, and adjustment does not account for uncertainty in the underlying ACS rate estimates.'
 },
 'limitations':[
   'Poverty rates are ratios of supplied estimates and are treated as observed values; sampling error, margins of error, and denominator-related precision are not modeled because the supplied data do not include uncertainty measures.',
   'Results depend on tract aggregation, the county boundary, and the contiguity definition; global Moran I establishes association, not cause.',
   'Queen weights yield two connected components among included tracts (492 and 2 tracts); there are no zero-neighbor islands. The two-tract component is retained, not artificially linked.'
 ],
 'artifacts':{'tract_context_csv':'tract_spatial_context.csv','methods':'methods.md'},
 'software':{'esda':esda.__version__,'libpysal':libpysal.__version__}
}
with open(os.path.join(ws,'king_spatial_pattern.json'),'w') as f: json.dump(result,f,indent=2,allow_nan=False)
print('wrote',[(x,os.path.getsize(os.path.join(ws,x))) for x in ['king_spatial_pattern.json','tract_spatial_context.csv']])
print('queen',mq.I,mq.EI,mq.p_sim,'rook',mr.I,mr.EI,mr.p_sim,'context rows',len(context),'incl',sum(context.analysis_status=='included'),'local bh',sum(reject))