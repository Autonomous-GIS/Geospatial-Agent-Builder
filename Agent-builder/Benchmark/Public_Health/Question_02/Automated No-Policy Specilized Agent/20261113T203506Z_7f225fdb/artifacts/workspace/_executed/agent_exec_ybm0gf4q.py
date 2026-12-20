import pandas as pd,numpy as np,os,json
p=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']; a=pd.read_csv(p+'/health_indicator_options.csv',dtype={'tractfips':str}); b=pd.read_csv(p+'/places_nyc_tracts.csv',dtype={'tractfips':str}); d=a.merge(b[['tractfips','countyname','totalpopulation']],on='tractfips',validate='one_to_one'); A='casthma_crudeprev'; D='diabetes_crudeprev';N=len(d)
for pct in [.1,.2]:
 ta=d[A].quantile(1-pct); td=d[D].quantile(1-pct)
 aa=d[A]>=ta; dd=d[D]>=td; print('pct',pct,'cutoffs',ta,td,'counts',aa.sum(),dd.sum(),'overlap',(aa&dd).sum(),'jaccard',(aa&dd).sum()/(aa|dd).sum(),'overlap_pct_of_each', (aa&dd).sum()/aa.sum(),(aa&dd).sum()/dd.sum())
 if pct==.1:
  d['priority']=np.select([aa&dd,aa&~dd,~aa&dd],['both','asthma only','diabetes only'],default='neither')
  print('corr pearson/spearman',d[[A,D]].corr().iloc[0,1],d[[A,D]].corr(method='spearman').iloc[0,1])
  print('classes',d.priority.value_counts().to_dict())
  print(pd.crosstab(d.countyname,d.priority).to_string())
  print('priority rates in borough')
  print((pd.crosstab(d.countyname,d.priority).div(d.groupby('countyname').size(),axis=0)*100).round(1).to_string())
  print('percent of priority class borough')
  print((pd.crosstab(d.countyname,d.priority).div(pd.crosstab(d.countyname,d.priority).sum(axis=0),axis=1)*100).round(1).to_string())
  for typ in ['both','asthma only','diabetes only']:
   print('\n'+typ, d[d.priority==typ].groupby('countyname').size().to_dict())
  print('unique top lists by county counts')
  print('asthma-only tracts', d[d.priority=='asthma only'][['tractfips','countyname',A,D]].sort_values([A],ascending=False).head(15).to_string(index=False))
  print('diabetes-only tracts',d[d.priority=='diabetes only'][['tractfips','countyname',A,D]].sort_values([D],ascending=False).head(15).to_string(index=False))
  print('both top',d[d.priority=='both'][['tractfips','countyname',A,D]].sort_values([A],ascending=False).head(12).to_string(index=False))
# state
state={'objective':'Compare geographic consistency of modeled current-asthma and diabetes prevalence priorities across supplied NYC census tracts; describe divergence and limits as community-health-need proxies.','definitions':{'geography':'NYC census tracts keyed by tractfips; borough proxied by countyname','priority':'indicator-specific tracts at or above the empirical 90th-percentile value; sensitivity checked at 80th percentile','measures':'supplied modeled crude prevalence estimates, apparently percentages; source vintage/method not specified in supplied files'},'inputs':[{'path':p+'/health_indicator_options.csv','n':len(a),'provenance':'user-supplied; metadata absent'},{'path':p+'/places_nyc_tracts.csv','n':len(b),'provenance':'user-supplied; metadata absent; borough/population/geolocation fields'}],'completed_operations':['checked unique tract IDs, coverage and exact agreement of indicators across files','computed upper-tail priority overlap, rank association, borough distributions and threshold sensitivity'],'assumptions':['90th percentile is an analytic comparison threshold, not policy-defined priority','borough summary cannot resolve within-borough neighborhood pattern','tract estimates are area-level modeled crude prevalence, not individual diagnoses or comprehensive need'],'validation_gates':['key integrity: passed','missing indicator values: none','check threshold sensitivity: completed','source vintage/model/uncertainty: unavailable'],'next_action':'Communicate quantitative overlap and borough differences, with limitations and missing provenance.'}
open(w+'/skill_task_state.json','w').write(json.dumps(state,indent=2))