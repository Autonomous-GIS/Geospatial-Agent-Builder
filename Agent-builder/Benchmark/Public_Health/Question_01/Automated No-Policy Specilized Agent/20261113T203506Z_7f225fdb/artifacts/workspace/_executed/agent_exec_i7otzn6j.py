import os, pandas as pd, numpy as np, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(d/'places_nyc_tracts.csv')
x=df.copy(); x['prev']=pd.to_numeric(x.casthma_crudeprev); x['rank']=x.prev.rank(method='min',ascending=False).astype(int)
x[['lon','lat']]=x.geolocation.str.extract(r'POINT \(([-\d.]+) ([-\d.]+)\)').astype(float)
# ranking ties preserved, make stable display
cols=['rank','countyname','tractfips','casthma_crudeprev','casthma_crude95ci','totalpop18plus','lat','lon']
hi=x[x.prev>=14.6].sort_values(['prev','tractfips'],ascending=[False,True])[cols]
hi.to_csv(w/'nyc_highest_asthma_tracts_ge_14_6.csv',index=False)
# borough descriptive summary: unweighted tract estimates
b=x.groupby('countyname').agg(tract_count=('tractfips','nunique'),mean_tract_prevalence_pct=('prev','mean'),median_tract_prevalence_pct=('prev','median'),p90_tract_prevalence_pct=('prev',lambda a:a.quantile(.9)),max_tract_prevalence_pct=('prev','max')).round(2).reset_index().sort_values('mean_tract_prevalence_pct',ascending=False)
b.to_csv(w/'nyc_asthma_borough_summary.csv',index=False)
# top decile distribution
N=len(x); n=int(np.ceil(N*.10)); top=x.nsmallest(n,'rank')
# top-10 list preserve one row per rank slot but ID tie break
x.sort_values(['prev','tractfips'],ascending=[False,True]).head(10)[cols].to_csv(w/'nyc_asthma_top10.csv',index=False)
# state record
state={
 'objective':'Identify NYC census tracts with highest modeled current-asthma prevalence and provide geographic summary.',
 'definitions':{'outcome':'casthma_crudeprev, interpreted from supplied PLACES-style field as modeled crude prevalence of current asthma; percentages. CI field casthma_crude95ci.','population':'NYC census tracts in supplied CSV (2,231 unique tract FIPS, five borough counties); age/population denominator represented by totalpop18plus for context only.','geography':'tract geography; borough assignment from countyname; point coordinates are supplied tract geolocation points, not resident locations.','time':'estimate reference year/vintage not present in the supplied CSV; unknown.'},
 'selected_method':'Descriptive rank of tract-level crude prevalence; summarize borough distributions using unweighted mean/median of tract estimates; identify top decile by rank. No causal, cluster, or resident-weighted city estimate.',
 'required_inputs':[{'path':str(d/'places_nyc_tracts.csv'),'units':'prevalence percentage and 95% CI; tract GEOIDs; population counts; location points','provenance':'provided project input, filename places_nyc_tracts.csv; source/published data year not documented in file'}],
 'verified_evidence':{'tracts':int(x.tractfips.nunique()),'borough_counts':x.countyname.value_counts().to_dict(),'prevalence_range_pct':[float(x.prev.min()),float(x.prev.max())],'top_decile_n':int(n),'top_decile_threshold_pct':float(top.prev.min()),'top_decile_borough_counts':top.countyname.value_counts().to_dict(),'tracts_at_or_above_14_6_pct':int((x.prev>=14.6).sum()),'files':['nyc_highest_asthma_tracts_ge_14_6.csv','nyc_asthma_borough_summary.csv','nyc_asthma_top10.csv']},
 'completed_operations':['Validated unique tract count, borough coverage, missingness, prevalence range and geolocation parsing.','Ranked tracts by supplied modeled prevalence; preserved tied top-end values.','Calculated descriptive unweighted borough summaries and top-decile borough counts.'],
 'unresolved_assumptions':['The supplied file does not state source release, estimate reference year, model documentation, or tract boundary vintage.','Borough means describe the average tract estimate, not borough-wide adult prevalence; no valid combined city denominator/estimate was constructed.','Small-area modeled estimates have uncertainty; confidence intervals overlap and rankings should not be interpreted as statistically distinct.'],
 'validation_gates':{'tracts_unique':bool(x.tractfips.nunique()==len(x)),'all_prevalence_present':bool(x.prev.notna().all()),'all_geolocations_parse':bool(x[['lat','lon']].notna().all().all()),'borough_total_matches':bool(x.groupby('countyname').tractfips.nunique().sum()==2231)},
 'next_action':'Report geographic pattern and highest values with year/provenance caveat; advise obtaining metadata or current source release before policy use.'
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('highest>=14.6 rows:',len(hi)); print(hi.to_string(index=False)); print('borough summary'); print(b.to_string(index=False)); print('saved',*[str(w/f) for f in ['nyc_highest_asthma_tracts_ge_14_6.csv','nyc_asthma_borough_summary.csv','nyc_asthma_top10.csv','skill_task_state.json']],sep='\n')