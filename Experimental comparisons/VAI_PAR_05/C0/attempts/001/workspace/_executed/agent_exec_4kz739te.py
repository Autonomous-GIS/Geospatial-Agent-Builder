import pandas as pd, numpy as np, os
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv'); pop=pd.read_csv(p+'/county_population.csv'); fl=h[h.state.eq('FL')].copy(); fl['beds_imp']=fl.beds.fillna(fl.type.map(fl.groupby('type').beds.median()))
sc={}
for status,name in [('OPEN','open'),(None,'all')]:
 d=fl if status is None else fl[fl.status.eq(status)]
 for beds_col,suf in [('beds','known'),('beds_imp','type_median')]:
  x=d.groupby('county_fips')[beds_col].sum(min_count=1)
  # pandas sum skips NaN; if no known result missing means zero
  sc[f'{name}_{suf}']=x
res=pop[pop.state_name.eq('Florida')][['GEOID','county_name','population_2024']].copy(); res.GEOID=res.GEOID.astype(int); res=res.rename(columns={'GEOID':'county_fips','county_name':'county','population_2024':'population'})
for k,x in sc.items():
 res[k+'_beds']=res.county_fips.map(x).fillna(0)
 res[k+'_per_1000']=res[k+'_beds']/res.population*1000
 res[k+'_rank']=res[k+'_per_1000'].rank(method='min',ascending=False).astype(int)
print('scenario rate ranges',[(k,res[k+'_per_1000'].min(),res[k+'_per_1000'].max()) for k in sc])
for i,a in enumerate(sc):
 for b in list(sc)[i+1:]:
  print(a,b, 'spearman',res[a+'_rank'].corr(res[b+'_rank'],method='spearman'),'maxrankdelta',(res[a+'_rank']-res[b+'_rank']).abs().max(),'mean', (res[a+'_rank']-res[b+'_rank']).abs().mean())
for k in sc:
 print('\n',k,'top',res.nlargest(5,k+'_per_1000')[['county',k+'_per_1000']].values.tolist(), 'bottom',res.nsmallest(5,k+'_per_1000')[['county',k+'_per_1000']].values.tolist())
rankcols=[k+'_rank' for k in sc]; ratecols=[k+'_per_1000' for k in sc]
res['rankspread']=res[rankcols].max(axis=1)-res[rankcols].min(axis=1)
res['ratespread']=res[ratecols].max(axis=1)-res[ratecols].min(axis=1)
print('any ranking changes', (res.rankspread>0).sum(), 'rank spread max rows',res.nlargest(10,'rankspread')[['county','rankspread']+rankcols].to_string(index=False))
print('largest rate spreads',res.nlargest(10,'ratespread')[['county','ratespread']+ratecols].to_string(index=False))
print('no hospitals',len(set(res.county_fips)-set(fl.county_fips)),res[res.county_fips.isin(set(res.county_fips)-set(fl.county_fips))].county.tolist())