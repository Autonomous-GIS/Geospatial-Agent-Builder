import os,json,pandas as pd,numpy as np
from scipy import stats
from pathlib import Path
root=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
p=pd.read_csv(data/'places_nyc_tracts.csv',dtype={'tractfips':str})
s=pd.read_csv(data/'svi_nyc_tracts.csv',dtype={'FIPS':str})
# preserve SVI missing/suppression sentinel as missing
svicols=['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']
s[svicols]=s[svicols].replace(-999,np.nan)
d=p.merge(s,left_on='tractfips',right_on='FIPS',how='left',validate='one_to_one',indicator=True)
assert len(d)==len(p) and (d['_merge']=='both').all()
assert not p.tractfips.duplicated().any() and not s.FIPS.duplicated().any()
metrics={}
for col in ['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']:
 z=d[['casthma_crudeprev',col]].dropna(); x=z[col]; y=z.casthma_crudeprev
 r=stats.pearsonr(x,y); rho=stats.spearmanr(x,y)
 metrics[col]={'n':len(z),'pearson_r':float(r.statistic),'pearson_p_naive':float(r.pvalue),'spearman_rho':float(rho.statistic),'spearman_p_naive':float(rho.pvalue),
 'ols_pp_change_per_0.1_rank':float(np.polyfit(x,y,1)[0]*.1), 'svi_median':float(x.median()),'asthma_mean':float(y.mean()),'asthma_sd':float(y.std())}
 # quintile contrast using quantile groups, percentile cutpoints
 z=z.copy(); z['q']=pd.qcut(z[col],5,labels=False,duplicates='drop')+1
 metrics[col]['quintile_nmeans']={str(int(k)):float(v) for k,v in z.groupby('q',observed=True).casthma_crudeprev.mean().items()}
 metrics[col]['q5_minus_q1_pp']=metrics[col]['quintile_nmeans'].get('5',np.nan)-metrics[col]['quintile_nmeans'].get('1',np.nan)
# borough specific overall-index correlation
borough={}
for b,g in d.groupby('countyname'):
 z=g[['casthma_crudeprev','RPL_THEMES']].dropna()
 borough[b]={'n':len(z),'r':float(z.casthma_crudeprev.corr(z.RPL_THEMES)),'rho':float(z.casthma_crudeprev.corr(z.RPL_THEMES,method='spearman'))}
# fixed borough OLS slope pooled, HC robust but not spatial; included purely sensitivity descriptive
z=d[['casthma_crudeprev','RPL_THEMES','countyname']].dropna().copy()
z['rank_01']=z.RPL_THEMES*10
import statsmodels.formula.api as smf
model=smf.ols('casthma_crudeprev ~ rank_01 + C(countyname)',data=z).fit()
metrics['borough_adjusted_slope_pp_per_0.1_rank']=float(model.params['rank_01'])
# Missingness audit
miss={c:int(d[c].isna().sum()) for c in ['casthma_crudeprev']+svicols}
missing_by_borough={str(k):int(v) for k,v in d.groupby('countyname').RPL_THEMES.apply(lambda x:x.isna().sum()).items()}
rows={'n_places':len(p),'n_svi':len(s),'matched':int((d['_merge']=='both').sum()),'places_unmatched':int((d['_merge']=='left_only').sum()),'svi_only':int(len(s)-d.FIPS.nunique()), 'missing_counts_after_sentinel':miss,'missing_overall_by_borough':missing_by_borough,
 'asthma_minmax': [float(p.casthma_crudeprev.min()),float(p.casthma_crudeprev.max())], 'places_borough_tracts':{str(k):int(v) for k,v in p.countyname.value_counts().items()}, 'pearson_by_borough':borough,'metrics':metrics,'svi_only_examples':s.loc[~s.FIPS.isin(p.tractfips),'FIPS'].head(10).tolist(), 'svi_only_count':int((~s.FIPS.isin(p.tractfips)).sum())}
# Save joined analytic output with normalized FIPS, no geometry/PII
out=d.drop(columns=['_merge'])
out.to_csv(root/'nyc_asthma_svi_tract_join.csv',index=False)
(root/'nyc_asthma_svi_analysis.json').write_text(json.dumps(rows,indent=2))
state={'objective':'Assess tract-level geographic association of modeled adult current-asthma prevalence with supplied NYC SVI indicators, and limits of association/causal inference.',
'definitions':{'outcome':'PLACES casthma_crudeprev; supplied tract-level modeled/crude prevalence estimate, numeric values in percent (as indicated by source field and values).','predictors':'SVI relative percentile-rank fields RPL_THEMES, RPL_THEME1..4; higher rank presumed more vulnerability per field convention, metadata not included.','unit':'Census tract; tract-level ecological comparison; unweighted area-wise association.'},
'method':'Exact tract FIPS one-to-one left join; convert SVI -999 sentinels to missing; descriptive Pearson and Spearman correlations and quintile contrasts; borough-stratified correlations and borough-adjusted OLS descriptive sensitivity. No causal model.',
'inputs':[{'path':str(data/'places_nyc_tracts.csv'),'rows':len(p),'key':'tractfips','outcome':'casthma_crudeprev','provenance':'supplied file; release/year metadata absent'}, {'path':str(data/'svi_nyc_tracts.csv'),'rows':len(s),'key':'FIPS','indicators':svicols,'provenance':'supplied file; release/year metadata absent'}],
'evidence':{'join_coverage':f"{rows['matched']} of {rows['n_places']} PLACES tracts exact FIPS match; {rows['svi_only_count']} SVI-only tracts",'analysis_artifacts':['nyc_asthma_svi_tract_join.csv','nyc_asthma_svi_analysis.json']},
'completed_operations':['schema/missingness/uniqueness audit','FIPS join','sentinel normalization','tract-level correlation, quintile, borough sensitivity summaries'],
'assumptions_unresolved':['source release years, census boundary vintage, geographic comparability beyond exact FIPS membership, model methods, weighting, and uncertainty details are not documented in supplied files','associations are ecological and unweighted; spatial dependence and uncertainty of prevalence estimates not modeled'],
'validation_gates':['unique keys and one-to-one join','no PLACES tract unmatched','missing/sentinel handling'], 'next_action':'Interpret only descriptive geographic association; clearly state no causal inference and comparability limits.'}
(root/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(json.dumps({k:v for k,v in rows.items() if k not in ['metrics','pearson_by_borough']},indent=2))
print('METRICS',json.dumps(metrics,indent=2))
print('BOROUGHS',json.dumps(borough,indent=2))
print('join_path',root/'nyc_asthma_svi_tract_join.csv')