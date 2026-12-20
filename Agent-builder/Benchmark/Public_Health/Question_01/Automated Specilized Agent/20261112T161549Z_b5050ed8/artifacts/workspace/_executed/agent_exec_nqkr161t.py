import pandas as pd, os, re
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(D/'places_nyc_tracts.csv'); df['v']=pd.to_numeric(df.casthma_crudeprev); df['borough']=df.countyname.map({'Bronx':'Bronx','Kings':'Brooklyn','New York':'Manhattan','Queens':'Queens','Richmond':'Staten Island'})
df=df.sort_values(['v','tractfips'],ascending=[False,True]).reset_index(drop=True);df['rank']=df.index+1
# print borough-specific max tract and CIs
print(df.loc[df.groupby('borough').v.idxmax(),['borough','tractfips','v','casthma_crude95ci','totalpop18plus']].sort_values('borough').to_string(index=False))
print('\n>=14.6 count',len(df[df.v>=14.6]), '>=14.4',len(df[df.v>=14.4]))
print('\nall >=14.6')
print(df[df.v>=14.6][['rank','borough','tractfips','totalpop18plus','v','casthma_crude95ci']].to_string(index=False))
# write top10 tie inclusive as top list and update borough summary with clearer fields
x=df[df.v>=df.iloc[9].v].copy()
x[['rank','borough','tractfips','totalpop18plus','v','casthma_crude95ci','geolocation']].rename(columns={'v':'current_asthma_crude_prevalence_pct','totalpop18plus':'adult_population_context'}).to_csv(W/'nyc_asthma_highest_tied_14_6plus.csv',index=False)
# update the borough summary to include max FIPS and clear area-mean definition
summary=df.groupby('borough').agg(tract_count=('tractfips','size'),mean_tract_estimate_pct=('v','mean'),median_tract_estimate_pct=('v','median')).reset_index()
maxrows=df.loc[df.groupby('borough').v.idxmax(),['borough','tractfips','v']].rename(columns={'tractfips':'maximum_tract_geoid','v':'borough_max_estimate_pct'})
summary=summary.merge(maxrows,on='borough')
hi20=df[df.v>=df.iloc[19].v].groupby('borough').size().rename('count_at_or_above_top20_cutoff_14_4pct').reset_index()
summary=summary.merge(hi20,on='borough',how='left').fillna({'count_at_or_above_top20_cutoff_14_4pct':0})
summary=summary[['borough','tract_count','mean_tract_estimate_pct','median_tract_estimate_pct','borough_max_estimate_pct','maximum_tract_geoid','count_at_or_above_top20_cutoff_14_4pct']]
summary.to_csv(W/'nyc_asthma_borough_summary.csv',index=False)
print('\nwritten',len(x),'tie-inclusive rows')
# state include source verification limitation
p=W/'skill_task_state.json';import json
s=json.loads(p.read_text()); s['verified_evidence'].append({'observation':'Borough-level unweighted means: Bronx 12.10%, Brooklyn 10.60%, Staten Island 10.15%, Manhattan 9.25%, Queens 9.13%; maxima vary from Manhattan 13.5% to Bronx 16.6%.','artifact':'nyc_asthma_borough_summary.csv'})
s['completed_operations'].append('Verified the top-10 cutoff tie (15 tracts at >=14.6%) and computed each borough maximum and unweighted mean.')
s['next_action']='Present highest tie-inclusive tracts, borough distribution, uncertainty and vintage limitation.'
p.write_text(json.dumps(s,indent=2))
