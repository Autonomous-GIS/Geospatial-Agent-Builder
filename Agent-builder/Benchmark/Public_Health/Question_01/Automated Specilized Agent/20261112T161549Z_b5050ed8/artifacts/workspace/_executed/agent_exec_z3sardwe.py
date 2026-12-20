import pandas as pd, numpy as np, re, json, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(D/'places_nyc_tracts.csv')
# convert numeric and CI columns; dataset values are percentages (not proportions)
def ci_parse(s):
 m=re.search(r'\(?\s*([0-9.]+)\s*,\s*([0-9.]+)\s*\)?',str(s))
 return (float(m.group(1)),float(m.group(2))) if m else (np.nan,np.nan)
df[['ci_low','ci_high']]=pd.DataFrame(df['casthma_crude95ci'].map(ci_parse).tolist(),index=df.index)
df['borough']=df['countyname'].map({'Bronx':'Bronx','Kings':'Brooklyn','New York':'Manhattan','Queens':'Queens','Richmond':'Staten Island'})
df['estimate']=pd.to_numeric(df.casthma_crudeprev,errors='coerce')
df=df.sort_values(['estimate','tractfips'],ascending=[False,True]).reset_index(drop=True)
df['rank']=np.arange(1,len(df)+1)
cols=['rank','borough','countyname','tractfips','totalpop18plus','estimate','ci_low','ci_high','geolocation']
print('quality:',{'n_rows':len(df),'unique_tracts':df.tractfips.nunique(),'missing_estimates':int(df.estimate.isna().sum()),'missing_ci':int(df.ci_low.isna().sum()),'invalid_borough':int(df.borough.isna().sum()),'estimate_minmax':[float(df.estimate.min()),float(df.estimate.max())]})
print('TOP 12\n'+df.head(12)[cols].to_string(index=False))
print('\nTop20 boroughs:\n',df.head(20).groupby('borough').size().reindex(['Bronx','Brooklyn','Manhattan','Queens','Staten Island'],fill_value=0).to_string())
print('Top20 values:',df.head(20).estimate.tolist())
print('count >=14',int((df.estimate>=14).sum()),'by borough',df.loc[df.estimate>=14].borough.value_counts().reindex(['Bronx','Brooklyn','Manhattan','Queens','Staten Island'],fill_value=0).to_dict())
# top 5 percent n=ceil(5%) as sorted; borough distribution and proportion within borough
n5=int(np.ceil(len(df)*.05)); top5=df.head(n5)
print('top5% n',n5, 'cutoff',top5.estimate.min(), 'counts',top5.borough.value_counts().reindex(['Bronx','Brooklyn','Manhattan','Queens','Staten Island'],fill_value=0).to_dict())
print('top5% share of each borough', (top5.borough.value_counts()/df.borough.value_counts()).reindex(['Bronx','Brooklyn','Manhattan','Queens','Staten Island']).round(3).to_dict())
# Borough distribution across all estimates; unweighted mean and median explicit
print('borough summaries\n',df.groupby('borough').estimate.agg(['count','mean','median','min','max']).reindex(['Bronx','Brooklyn','Manhattan','Queens','Staten Island']).round(2).to_string())
print('top20 full\n',df.head(20)[cols].to_string(index=False))
# Save ordered full ranking, top20 and borough summaries
allout=df[cols].rename(columns={'estimate':'current_asthma_crude_prevalence_pct','ci_low':'ci95_low_pct','ci_high':'ci95_high_pct','totalpop18plus':'adult_population_context'}).copy()
allout.to_csv(W/'nyc_asthma_tract_rankings.csv',index=False)
top20=allout.head(20); top20.to_csv(W/'nyc_asthma_top20.csv',index=False)
summary=df.groupby('borough').agg(tract_count=('tractfips','nunique'),unweighted_mean_tract_estimate=('estimate','mean'),median_tract_estimate=('estimate','median'),top20_count=('rank',lambda s:int((s<=20).sum())),top5pct_count=('rank',lambda s:int((s<=n5).sum()))).reindex(['Bronx','Brooklyn','Manhattan','Queens','Staten Island']).reset_index()
summary.to_csv(W/'nyc_asthma_borough_summary.csv',index=False)
# state update
sp=W/'skill_task_state.json'; state=json.loads(sp.read_text()); state['verified_evidence']=[
 {'observation':'Input CSV contains 2,231 rows and 2,231 unique tract GEOIDs; all asthma estimates and 95% CI fields are nonmissing.','artifact':'../data/places_nyc_tracts.csv'},
 {'observation':'Highest reported crude modeled estimate is 16.6% (tract 36005031900, Bronx; CI 14.7–18.4); top 20 tract estimates range 14.1–16.6%.','artifact':'nyc_asthma_top20.csv'},
 {'observation':'Top 20: Bronx 9, Brooklyn 10, Queens 1; Manhattan and Staten Island 0.','artifact':'nyc_asthma_borough_summary.csv'}]
state['completed_operations']=['Parsed and validated tract prevalence point estimates and 95% confidence intervals.','Ranked all 2,231 tracts in descending estimate, retaining FIPS and borough.','Summarized top 20 and top 5% spatial distribution by borough; computed unweighted borough means separately.','Saved full ranked table and top-20/b​​orough-summary CSV artifacts.']
state['next_action']='Validate ties, source/population interpretation and artifact outputs; provide ranked results with vintage limitation and uncertainty caveat.'
sp.write_text(json.dumps(state,indent=2))
print('\nArtifacts',[(p.name,p.stat().st_size) for p in [W/'nyc_asthma_tract_rankings.csv',W/'nyc_asthma_top20.csv',W/'nyc_asthma_borough_summary.csv']])
