import pandas as pd, numpy as np, os, json
p=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
a=pd.read_csv(p+'/health_indicator_options.csv',dtype={'tractfips':str})
b=pd.read_csv(p+'/places_nyc_tracts.csv',dtype={'tractfips':str})
d=a.merge(b[['tractfips','countyname','totalpopulation','casthma_crude95ci','diabetes_crude95ci']],on='tractfips',validate='one_to_one')
x='casthma_crudeprev'; y='diabetes_crudeprev'
for pct in [.1,.2,.25]:
 n=int(np.ceil(len(d)*pct))
 d['r_a']=d[x].rank(method='first',ascending=False); d['r_d']=d[y].rank(method='first',ascending=False)
 A=set(d.nsmallest(n,x).tractfips); D=set(d.nsmallest(n,y).tractfips)
 # nsmallest unsuitable descending; use rank
 A=set(d.loc[d.r_a<=n,'tractfips']);D=set(d.loc[d.r_d<=n,'tractfips'])
 print('\nTOP',pct,'n',n,'thresholds',d.loc[d.r_a<=n,x].min(),d.loc[d.r_d<=n,y].min(),'overlap',len(A&D),'Jaccard',len(A&D)/len(A|D),'recall',len(A&D)/n,'chance',pct)
 if pct==.1:
  d['class']=np.select([d.r_a<=n,d.r_d<=n],['both','asthma_only','diabetes_only'],default='neither')
  print('counts',d['class'].value_counts().to_dict())
  print('pearson spearman',d[[x,y]].corr(method='pearson').iloc[0,1], d[[x,y]].corr(method='spearman').iloc[0,1])
  print('borough all',d.groupby('countyname').size().to_dict())
  print('priority cross',pd.crosstab(d.countyname,d['class']).to_string())
  print('borough prev medians',d.groupby('countyname')[[x,y]].median().round(1).to_string())
  print('both tracts',d[d['class']=='both'][['tractfips','countyname',x,y]].sort_values('countyname').to_string(index=False))
  print('\nasthma only',d[d['class']=='asthma_only'][['tractfips','countyname',x,y]].sort_values([ 'countyname',x],ascending=[True,False]).to_string(index=False))
  print('\ndiabetes only',d[d['class']=='diabetes_only'][['tractfips','countyname',x,y]].sort_values(['countyname',y],ascending=[True,False]).to_string(index=False))
# save substantive record
state={'objective':'Compare geographic consistency of modeled current-asthma and diabetes prevalence priorities across supplied NYC census tracts; describe divergence and limits as community-health-need proxies.','definitions':{'geography':'tracts keyed by tractfips; borough represented by countyname','priority':'highest 10% of tract prevalence values per indicator (223 tracts; ranked values, no ties handling issue); sensitivity highest 20%','measures':'supplied modeled crude prevalence estimates, apparently percent; source vintage/method not documented in supplied files'},'inputs':[{'path':p+'/health_indicator_options.csv','n':len(a),'units':'tract rows','provenance':'user-supplied; metadata absent'},{'path':p+'/places_nyc_tracts.csv','n':len(b),'units':'tract rows; includes borough, population, CIs, geolocation','provenance':'user-supplied; metadata absent'}],'completed_operations':['validated unique tract keys and exact one-to-one key coverage','confirmed indicator values agree between supplied files','computed rank correlations, upper-tail overlaps, borough distributions'],'assumptions':['top decile used as operational priority threshold, not a clinical or policy-defined cutoff','borough comparisons based on countyname only; no neighborhood boundary analysis'],'validation_gates':['verify missingness and key integrity','compare top-decile definition sensitivity','avoid ecological inference and avoid treating indicators as comprehensive need'],'next_action':'Report observed rank/overlap and borough patterns; communicate provenance and interpretation limits.'}
open(w+'/skill_task_state.json','w').write(json.dumps(state,indent=2))