import os, pandas as pd, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(D/'acs_fl.csv', dtype={'GEOID':str})
md=df.loc[(df['state']==12)&(df['county']==86)].copy()
md['median_household_income_usd_est']=pd.to_numeric(md['median_household_income_usd_est'], errors='coerce')
md['total_population_est']=pd.to_numeric(md['total_population_est'], errors='coerce')
md=md.sort_values(['median_household_income_usd_est','GEOID'], ascending=[False,True], na_position='last').reset_index(drop=True)
valid=md['median_household_income_usd_est'].notna()
md['rank']=pd.Series(pd.NA,index=md.index,dtype='Int64')
md.loc[valid,'rank']=md.loc[valid,'median_household_income_usd_est'].rank(method='min',ascending=False).astype('Int64')

def flag(r):
    income=r['median_household_income_usd_est']; pop=r['total_population_est']
    if pd.isna(income): return 'NO_INCOME_ESTIMATE'
    f=[]
    if income>=250001: f.append('AT_250001_CEILING_POSSIBLY_TOP_CODED')
    if pd.notna(pop) and pop<100: f.append('VERY_LOW_TOTAL_POPULATION_PROXY')
    elif pd.notna(pop) and pop<1000: f.append('LOW_TOTAL_POPULATION_PROXY')
    return ';'.join(f) if f else 'NO_FLAG_FROM_SUPPLIED_FIELDS_MOE_UNAVAILABLE'
md['reliability_screen']=md.apply(flag,axis=1)
out=md[['rank','GEOID','NAME','median_household_income_usd_est','total_population_est','reliability_screen']].rename(columns={'NAME':'tract_name','median_household_income_usd_est':'median_household_income_usd_est','total_population_est':'total_population_est'})
out.to_csv(W/'income_ranking.csv',index=False,na_rep='')
# Summaries
s=md[valid].copy()
tie=s.groupby('median_household_income_usd_est').size()
cap=s[s.median_household_income_usd_est>=250001]
low=s[s.total_population_est<1000]
print('rows',len(md),'ranked',len(s),'missing',len(md)-len(s),'ties groups',int((tie>1).sum()),'rows in ties',int(tie[tie>1].sum()),'cap',len(cap),'lowpop',len(low),'verylow',int((s.total_population_est<100).sum()))
print('min/max',s.median_household_income_usd_est.min(),s.median_household_income_usd_est.max(),'median',s.median_household_income_usd_est.median())
print('top',s.head(5)[['rank','GEOID','NAME','median_household_income_usd_est','total_population_est']].to_dict('records'))
print('bottom',s.tail(5)[['rank','GEOID','NAME','median_household_income_usd_est','total_population_est']].to_dict('records'))
print('pop-low rows',low[['GEOID','median_household_income_usd_est','total_population_est']].sort_values('total_population_est').to_dict('records'))