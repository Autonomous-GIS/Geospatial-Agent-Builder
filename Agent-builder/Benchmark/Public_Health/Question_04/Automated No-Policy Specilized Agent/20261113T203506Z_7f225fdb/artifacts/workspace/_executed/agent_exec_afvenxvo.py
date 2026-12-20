import os,pandas as pd, numpy as np
base=os.environ['AGENT_DATA_DIR']
a=pd.read_csv(os.path.join(base,'asthma_summary_a.csv'),dtype={'tractfips':str}).rename(columns={'asthma_burden_value':'prev_pct'})
b=pd.read_csv(os.path.join(base,'asthma_summary_b.csv'),dtype={'tractfips':str}).rename(columns={'asthma_burden_value':'b_value'})
s=pd.read_csv(os.path.join(base,'places_nyc_tracts.csv'),dtype={'tractfips':str})
print('duplicates/missing:', a.tractfips.duplicated().sum(), b.tractfips.duplicated().sum(),s.tractfips.duplicated().sum(), 'key sets',len(set(a.tractfips)&set(s.tractfips)),len(set(b.tractfips)&set(s.tractfips)))
x=a.merge(b,on='tractfips',validate='one_to_one').merge(s[['tractfips','countyname','totalpopulation','totalpop18plus','casthma_crudeprev','casthma_crude95ci']],on='tractfips',validate='one_to_one')
x['totalpop_est']=x.totalpopulation*x.prev_pct/100
x['adult_est']=x.totalpop18plus*x.prev_pct/100
print('max residual b-totalpop pct', (x.b_value-x.totalpop_est).abs().max(),'max diff a-source', (x.prev_pct-x.casthma_crudeprev).abs().max())
for col in ['prev_pct','b_value','adult_est']:
 print('\nTOP',col)
 print(x.nlargest(12,col)[['tractfips','countyname','prev_pct','b_value','totalpopulation','totalpop18plus','adult_est','casthma_crude95ci']].to_string(index=False))
print('\nCorrelation and rankings')
print(x[['prev_pct','b_value','adult_est','totalpopulation','totalpop18plus']].corr().round(3).to_string())
for col in ['prev_pct','b_value','adult_est']:
 print(col,'top quartile IDs',x.nlargest(5,col).tractfips.tolist())
