import os, json, numpy as np, pandas as pd, geopandas as gpd
from pathlib import Path
from libpysal.weights import Queen,KNN
from esda import Moran,Moran_Local
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import cdist
from statsmodels.stats.multitest import multipletests
base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
acs=pd.read_csv(base/'acs_tx.csv',dtype={'GEOID':'string'})
geo=gpd.read_file(base/'tracts_tx.gpkg',where="COUNTYFP = '453'"); geo.GEOID=geo.GEOID.astype('string')
assert len(geo)==290 and geo.GEOID.is_unique and acs.GEOID.is_unique
allm=geo.merge(acs[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',how='left',validate='one_to_one',indicator=True)
assert (allm._merge=='both').all()
valid=allm.loc[allm.poverty_universe_est>0].copy(); valid['poverty_rate']=valid.below_poverty_est/valid.poverty_universe_est
assert len(valid)==289 and valid.poverty_rate.between(0,1).all()
mp=valid.to_crs('EPSG:26914')
wq=Queen.from_dataframe(mp,ids=mp.GEOID.tolist()); assert (wq.sparse!=wq.sparse.T).nnz==0; wq.transform='r'
cent=mp.copy(); cent.geometry=mp.geometry.centroid
wk=KNN.from_dataframe(cent,ids=cent.GEOID.tolist(),k=4); wk.symmetrize(inplace=True); assert (wk.sparse!=wk.sparse.T).nnz==0; wk.transform='r'
y=valid.set_index('GEOID').loc[wq.id_order,'poverty_rate'].to_numpy()
fits={}; tabs={}; stats={}
for model,w,seed in [('queen',wq,711),('knn4_union',wk,712)]:
 np.random.seed(seed)
 gstat=Moran(y,w,transformation='r',permutations=9999,two_tailed=True)
 loc=Moran_Local(y,w,transformation='r',permutations=9999,geoda_quads=False,n_jobs=1,keep_simulations=False,seed=seed)
 reject,padj,_,_=multipletests(loc.p_sim,alpha=.05,method='fdr_bh')
 tab=pd.DataFrame(index=pd.Index(w.id_order,name='GEOID'))
 tab[model+'_local_I']=loc.Is; tab[model+'_p_perm']=loc.p_sim; tab[model+'_p_fdr_bh']=padj
 tab[model+'_quadrant']=pd.Series(loc.q,index=w.id_order).map({1:'HH',2:'LH',3:'LL',4:'HL'})
 tab[model+'_fdr_significant']=reject
 tab[model+'_local_result']=np.where(reject,tab[model+'_quadrant'],'Not significant')
 tab[model+'_neighbors_n']=[len(w.neighbors[g]) for g in w.id_order]
 tabs[model]=tab
 comp,_=connected_components(w.sparse,directed=False,return_labels=True)
 deg=np.array([len(w.neighbors[g]) for g in w.id_order])
 stats[model]={'global_moran_I':float(gstat.I),'global_permutation_p':float(gstat.p_sim),'global_expected_I':float(gstat.EI),'global_normal_z':float(gstat.z_norm),'global_normal_p':float(gstat.p_norm),'local_significant_fdr05':int(reject.sum()),'local_significant_counts':tab.loc[reject,model+'_quadrant'].value_counts().to_dict(),'local_uncorrected_p_lt_05':int((loc.p_sim<.05).sum()),'graph_nodes':w.n,'undirected_edges':int(w.sparse.nnz//2),'isolates':len(w.islands),'components':int(comp),'degree_min_median_max':[int(deg.min()),float(np.median(deg)),int(deg.max())]}

wide=valid.set_index('GEOID')[['NAME','poverty_universe_est','below_poverty_est','poverty_rate']].join(tabs['queen']).join(tabs['knn4_union'])
wide['significant_both']=wide.queen_fdr_significant & wide.knn4_union_fdr_significant
wide['same_significant_type_both']=wide.significant_both & wide.queen_quadrant.eq(wide.knn4_union_quadrant)
wide['significant_either']=wide.queen_fdr_significant | wide.knn4_union_fdr_significant
wide['same_quadrant_regardless_significance']=wide.queen_quadrant.eq(wide.knn4_union_quadrant)
wide['robust_local_result']=np.where(wide.same_significant_type_both,wide.queen_quadrant,np.where(wide.significant_both,'Significant both, type differs','Not significant with same type in both'))
# Assemble all 290 tracts, keeping the undefined-rate tract explicitly visible.
full=allm.set_index('GEOID')[['NAME','poverty_universe_est','below_poverty_est']].join(wide.drop(columns=['NAME','poverty_universe_est','below_poverty_est']))
full['in_analysis']=full.poverty_rate.notna()
full['exclusion_reason']=np.where(full.in_analysis,'','Zero poverty-universe denominator; rate undefined')
full=full.reset_index()
cols=['GEOID','NAME','poverty_universe_est','below_poverty_est','poverty_rate','in_analysis','exclusion_reason',
      'queen_neighbors_n','queen_local_I','queen_p_perm','queen_p_fdr_bh','queen_quadrant','queen_fdr_significant','queen_local_result',
      'knn4_union_neighbors_n','knn4_union_local_I','knn4_union_p_perm','knn4_union_p_fdr_bh','knn4_union_quadrant','knn4_union_fdr_significant','knn4_union_local_result',
      'significant_both','same_significant_type_both','significant_either','same_quadrant_regardless_significance','robust_local_result']
full=full[cols].sort_values('GEOID')
# Missing values for excluded row's inferential results intentionally remain blank.
csv_path=out/'travis_clustering_robustness.csv'; full.to_csv(csv_path,index=False,float_format='%.8g')
# topological graph edge-length summary for interpretation (centroid distance on KNN union)
xy=np.column_stack([cent.geometry.x,cent.geometry.y]); dm=cdist(xy,xy); ix={g:i for i,g in enumerate(cent.GEOID)}; ed=[]
for a in wk.id_order:
 for b in wk.neighbors[a]:
  if ix[a]<ix[b]: ed.append(dm[ix[a],ix[b]])
qdist=np.percentile(ed,[0,25,50,75,95,100]).tolist()
qct=pd.crosstab(wide.loc[wide.significant_both,'queen_quadrant'],wide.loc[wide.significant_both,'knn4_union_quadrant']).to_dict()
common=int(wide.same_significant_type_both.sum()); both=int(wide.significant_both.sum()); either=int(wide.significant_either.sum())
queen_only=int((wide.queen_fdr_significant & ~wide.knn4_union_fdr_significant).sum()); knn_only=int((~wide.queen_fdr_significant & wide.knn4_union_fdr_significant).sum())
assert len(full)==290 and full.in_analysis.sum()==289 and both==16 and common==16 and either==33
assert int(full.queen_fdr_significant.sum())==30 and int(full.knn4_union_fdr_significant.sum())==19
# The result table is tract-aligned, and the known zero-denominator tract is preserved.
assert full.GEOID.is_unique and full.loc[~full.in_analysis,'GEOID'].tolist()==['48453980000']
# Save a human-readable report.
report=f'''# Robustness of Travis County tract poverty-rate clustering

## Bottom line

The broad conclusion of positive spatial clustering is robust to both tested definitions of nearby tracts: global Moran’s I is positive and strong for both Queen contiguity (I = {stats['queen']['global_moran_I']:.3f}) and the symmetrized 4-nearest-centroid graph (I = {stats['knn4_union']['global_moran_I']:.3f}); each has a 9,999-permutation p-value of {stats['queen']['global_permutation_p']:.4f} (the Monte Carlo lower-resolution bound, i.e. p ≤ 0.0001). The *specific local pattern* is only partly robust. Of {either} tracts FDR-significant under at least one graph, {common} ({100*common/either:.1f}%) are significant under both and have the same Local Moran quadrant: {sum(wide.loc[wide.same_significant_type_both,'queen_quadrant']=='HH')} high-high (HH), {sum(wide.loc[wide.same_significant_type_both,'queen_quadrant']=='LL')} low-low (LL), and {sum(wide.loc[wide.same_significant_type_both,'queen_quadrant']=='LH')} low-high (LH) outlier. Thus, the core HH and LL groupings persist, but tract-by-tract significance and especially the extent of LL classification depend on the neighborhood definition.

## Data and operational definition

- Unit: Texas census tracts in Travis County (county FIPS 48453), joined by 11-digit GEOID; input includes {len(allm)} tracts. All {len(allm)} geometries matched one-to-one to the ACS estimates.
- Response: `below_poverty_est / poverty_universe_est`, a tract poverty rate among the ACS poverty universe (not a count and not divided by total population). One tract, GEOID 48453980000, has a zero poverty-universe denominator, so its rate is undefined; it is excluded from both graphs and the Moran analyses and retained in the CSV with an explicit exclusion flag. Analysis n = {len(valid)}.
- The supplied files do not identify the ACS estimate vintage or tract-boundary vintage. No external vintage or source verification was available. ACS sampling uncertainty was not modeled.
- Target: local and global spatial autocorrelation of tract rates. HH/LL are local same-direction associations; LH/HL are local spatial outliers. This is not a test of causal mechanisms, individual poverty, or population-adjusted risk.

## Neighborhood definitions and analysis

1. **Queen contiguity:** polygons are neighbors if they share an edge or vertex. County-only polygons were used; the resulting graph has {stats['queen']['graph_nodes']} nodes, {stats['queen']['undirected_edges']} undirected edges, no isolates, one connected component, and degree range {stats['queen']['degree_min_median_max'][0]}–{stats['queen']['degree_min_median_max'][2]} (median {stats['queen']['degree_min_median_max'][1]:g}).
2. **Symmetric 4-nearest-centroid union:** centroid distances computed after projection to EPSG:26914 (metres); every tract connects to its four closest centroids, with the neighbor links symmetrized by taking the union. Edge lengths in this undirected graph range from {qdist[0]/1000:.2f} to {qdist[-1]/1000:.2f} km (median {qdist[2]/1000:.2f} km). The graph has {stats['knn4_union']['graph_nodes']} nodes, {stats['knn4_union']['undirected_edges']} edges, no isolates, one component, and degree range {stats['knn4_union']['degree_min_median_max'][0]}–{stats['knn4_union']['degree_min_median_max'][2]} (median {stats['knn4_union']['degree_min_median_max'][1]:g}). This is straight-line centroid proximity, not road/network or barrier-aware distance.

Weights are row-standardized for both analyses. Global Moran permutation tests use 9,999 permutations; Local Moran uses 9,999 conditional permutations with fixed seeds (711 and 712). Local p-values are PySAL permutation pseudo-p-values, adjusted separately for each graph over all {len(valid)} tracts using Benjamini–Hochberg FDR at q = 0.05. Quadrants are HH/LH/LL/HL. The overall test and local tests answer different questions; global association does not establish that each local tract is a cluster. Local Moran identifies spatial association, not a Gi* hot spot.

## Results

| Nearby definition | Global Moran’s I | Permutation p | FDR-significant local tracts (q < 0.05) | By quadrant |
|---|---:|---:|---:|---|
| Queen contiguity | {stats['queen']['global_moran_I']:.4f} | ≤ 0.0001 | {stats['queen']['local_significant_fdr05']} | {', '.join(f'{v} {k}' for k,v in stats['queen']['local_significant_counts'].items())} |
| Symmetric 4-nearest-centroid union | {stats['knn4_union']['global_moran_I']:.4f} | ≤ 0.0001 | {stats['knn4_union']['local_significant_fdr05']} | {', '.join(f'{v} {k}' for k,v in stats['knn4_union']['local_significant_counts'].items())} |

Of the {both} tracts significant in both graphs, all {common} retain the same quadrant ({sum(wide.loc[wide.same_significant_type_both,'queen_quadrant']=='HH')} HH, {sum(wide.loc[wide.same_significant_type_both,'queen_quadrant']=='LL')} LL, {sum(wide.loc[wide.same_significant_type_both,'queen_quadrant']=='LH'} LH; no tract was significant in both as HL). Queen-only FDR-significant cases: {queen_only}; KNN-union-only: {knn_only}. The larger Queen LL count ({stats['queen']['local_significant_counts'].get('LL',0)} versus {stats['knn4_union']['local_significant_counts'].get('LL',0)}) is the clearest scale/graph sensitivity. This supports robust overall clustering and several persistent local groupings, not an invariant boundary or complete map of poverty clusters.

## Limitations and artifacts

Poverty rates are estimates with differing denominators; the analysis treats the supplied point estimates equally, without ACS margins of error or denominator-based rate modeling. Centroid KNN can link tracts across barriers and its effective distances vary; Queen and KNN encode different geographic concepts. County-edge truncation and tract scale (MAUP) remain, and no alternative county buffer, distance threshold, or time vintage was supplied. No causal or individual-level inference follows. The tract-by-tract results and exact statistics for both graphs are in `travis_clustering_robustness.csv`.
'''
(out/'interpretation.md').write_text(report)
# Update inspectable task record.
state={
'objective':'Assess robustness of the reported spatial clustering pattern of census-tract poverty rates in Travis County, Texas, across two nearby-tract definitions.',
'definitions':{'unit':'290 Travis County, Texas census tracts; stable ID GEOID.','response':'below_poverty_est / poverty_universe_est. One zero-denominator tract excluded from analysis, retained in deliverable.','cluster_construct':'Global/local Moran spatial autocorrelation; HH/LL same-direction association, HL/LH outlier.'},
'method':'Queen contiguity vs symmetrized union of each tract centroid’s 4 nearest neighbors in EPSG:26914. Row-standardized weights. Global Moran and Local Moran with 9,999 permutations; Local Moran p_sim BH-FDR separately over 289 tested tracts at 0.05.',
'inputs':[{'path':str(base/'acs_tx.csv'),'date_vintage':'Not specified','provenance':'User-provided local input','measurement':'poverty universe count and below-poverty count estimates'},{'path':str(base/'tracts_tx.gpkg'),'date_vintage':'Not specified','provenance':'User-provided local input','CRS':'EPSG:4326'}],
'evidence_artifacts':[str(csv_path),str(out/'interpretation.md')],
'operations_completed':['Inspected input schemas and versions.','Joined all 290 county tracts one-to-one with ACS table.','Excluded zero-denominator tract GEOID 48453980000 from rate analysis; retained row in CSV.','Projected analyzed polygons to EPSG:26914; checked valid/nonempty geometries and graph topology.','Constructed Queen and symmetrized 4-NN weights; both have no isolates and one component.','Ran known-pattern synthetic quadrant check.','Ran 9,999-permutation global and local Moran analyses, adjusted local p-values by BH-FDR per graph, and compared stable-ID results.','Saved CSV with tract-level results plus interpretation.'],
'verified_results':{'n_input':290,'n_analyzed':289,'excluded_zero_denominator':['48453980000'],'global':stats,'overlap_significant_both_same_type':common,'significant_either':either,'queen_only':queen_only,'knn_union_only':knn_only,'knn4_union_edge_distance_quantiles_m':[float(x) for x in qdist]},
'unresolved_assumptions':['ACS and tract geometry vintages unknown.','Centroid distances are straight-line, not network or barrier-aware.','ACS sampling uncertainty not modeled.','No explicit external definition/data for the originally reported pattern; operationalized as global/local Moran clustering of rates.'],
'validation_gates':['One-to-one join, unique IDs, denominator positive for analyzed tracts, finite rates: passed.','GEOID alignment; both graphs have 289 nodes, no isolates, one component; symmetric topology: passed.','Synthetic line case confirmed HH/LL quadrant orientation; all local outputs aligned and FDR values calculated: passed.','Global and local permutation tests with seeds and multiple testing correction reported: passed.','Robustness comparison reported with significant overlap and interpretation limits: passed.'],
'next_action':'Deliver travis_clustering_robustness.csv and interpretation.md; retain task record for audit.'}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2))
# validate files and key values after writing
check=pd.read_csv(csv_path)
assert len(check)==290 and check.GEOID.nunique()==290 and check.in_analysis.sum()==289
assert check.loc[check.GEOID=='48453980000','in_analysis'].iloc[0]==False
assert check.loc[check.in_analysis,'queen_fdr_significant'].sum()==30
assert check.loc[check.in_analysis,'knn4_union_fdr_significant'].sum()==19
print('saved',csv_path, csv_path.stat().st_size, 'bytes;', out/'interpretation.md',(out/'interpretation.md').stat().st_size,'bytes')
print('report snippet\n',report[:1300])
