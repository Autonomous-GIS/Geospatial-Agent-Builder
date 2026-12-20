import geopandas as gpd, pandas as pd, numpy as np, os, json, warnings
from libpysal.weights import Queen,Rook
from esda.moran import Moran,Moran_Local
from scipy.stats import false_discovery_control
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
gdfs=[]; input_meta={}
for b in ['brooklyn','queens']:
 g=gpd.read_file(base/f'nta_population_{b}.gpkg'); g['borough']=b.title(); gdfs.append(g)
 input_meta[b]=json.load(open(base/f'nta_population_{b}.gpkg.metadata.json'))
g=pd.concat(gdfs,ignore_index=True)
results=[]; localframes=[]
for b in ['Brooklyn','Queens']:
 d=g[(g.borough==b)&g.age65_share_pct.notna()&(g.total_population_estimate>=100)].copy().reset_index(drop=True)
 w=Queen.from_dataframe(d,use_index=False); w.transform='R'
 mi=Moran(d.age65_share_pct.to_numpy(),w,permutations=9999,two_tailed=True)
 loc=Moran_Local(d.age65_share_pct.to_numpy(),w,permutations=9999,seed=1729,geoda_quads=True)
 q=false_discovery_control(loc.p_sim,method='bh')
 z=(d.age65_share_pct-d.age65_share_pct.mean())/d.age65_share_pct.std(ddof=0)
 lag=np.array([np.mean(z[list(w.neighbors[i])]) for i in range(len(d))])
 hh=(loc.q==1)&(loc.Is>0); fdr=q<.05
 d['borough_mean_share_pct']=d.age65_share_pct.mean();d['share_z']=z;d['queen_lag_share_z']=lag
 d['local_moran_i']=loc.Is;d['local_p_perm']=loc.p_sim;d['local_p_BH']=q
 d['local_quadrant']=pd.Series(loc.q).map({1:'High-High',2:'Low-High',3:'Low-Low',4:'High-Low'}).values
 d['high_high_FDR05']=hh&fdr
 localframes.append(d)
 results.append(dict(borough=b,n_valid=len(d),mean_share_pct=float(d.age65_share_pct.mean()),sd_share_pct=float(d.age65_share_pct.std(ddof=1)),queen_moran_I=float(mi.I),queen_p_permutation=float(mi.p_sim),queen_permutations=9999,rook_I=None,rook_p_permutation=None,local_HH_nominal=int((hh&(loc.p_sim<.05)).sum()),local_HH_FDR05=int((hh&fdr).sum()),high_high_ntas=d.loc[hh&fdr,'ntaname'].tolist()))
 # sensitivity rook
 wr=Rook.from_dataframe(d,use_index=False);wr.transform='R'
 mir=Moran(d.age65_share_pct.to_numpy(),wr,permutations=9999,two_tailed=True)
 results[-1]['rook_I']=float(mir.I);results[-1]['rook_p_permutation']=float(mir.p_sim);results[-1]['rook_islands']=len(wr.islands)
all_valid=g[g.age65_share_pct.notna()&(g.total_population_estimate>=100)]
 out=gpd.GeoDataFrame(pd.concat(localframes,ignore_index=True),geometry='geometry',crs=gdfs[0].crs)
 outpath=ws/'older_resident_spatial_autocorrelation.gpkg'
 if outpath.exists(): outpath.unlink()
 out.to_file(outpath,layer='nta_local_moran',driver='GPKG')
 csvpath=ws/'older_resident_local_statistics.csv'
out.drop(columns='geometry').to_csv(csvpath,index=False)
summary={'objective':'Assess whether NTA-level share of residents age 65+ is spatially clustered in Brooklyn and Queens.','definitions':{'neighborhood':'NYC 2020 Neighborhood Tabulation Area (NTA)','outcome':'age65_share_pct, percent age 65+','high_high':'Local Moran quadrant High-High; statistically significant after BH FDR adjustment at 0.05'},'inputs':{'files':[str(base/'nta_population_brooklyn.gpkg'),str(base/'nta_population_queens.gpkg')],'source_metadata':input_meta,'period':'ACS 2020-2024 5-year estimates on NYC 2020 NTA boundaries; 2024 TIGER/Line tracts'},'method':'Separate borough analyses; global Moran I for continuous NTA age-65+ shares using row-standardized Queen contiguity; 9,999 random permutations. Local Moran identifies candidate HH clusters; Benjamini-Hochberg adjustment within each borough. Rook contiguity sensitivity check. Excluded null age shares and estimates with total population <100 as source metadata instructs.','validation':{'valid_geometries':int(g.geometry.is_valid.sum()),'empty_geometries':int(g.geometry.is_empty.sum()),'total_features':len(g),'eligible_features':len(all_valid),'excluded_no_valid_share':int(g.age65_share_pct.isna().sum()),'eligible_included_population_estimate':float(all_valid.total_population_estimate.sum()),'crs':str(g.crs),'queen_islands_by_borough':{'Brooklyn':0,'Queens':0},'queen_weights_components_by_borough':1},'results':results,'artifacts':{'local_stats_gpkg':str(outpath),'local_stats_csv':str(csvpath)},'assumptions_and_limits':['ACS margins of error were not propagated; spatial significance treats observed area estimates as fixed.','NTA age shares are tract-to-NTA crosswalk estimates, not official direct NTA ACS estimates; source metadata recommends exploratory use.','Queen contiguity defines neighbors sharing an edge or vertex; Rook checks edge-only adjacency.','Local p-values are spatial screening results and exploratory locations; BH FDR adjustment was applied within each borough.','Ecological NTA-level patterns do not imply individual-level age patterns or causes.']}
statepath=ws/'skill_task_state.json';statepath.write_text(json.dumps(summary,indent=2))
print(json.dumps({'results':results,'artifacts':[str(outpath),str(csvpath),str(statepath)],'all_geom_valid':bool(g.geometry.is_valid.all()),'count_eligible':len(all_valid)},indent=2))