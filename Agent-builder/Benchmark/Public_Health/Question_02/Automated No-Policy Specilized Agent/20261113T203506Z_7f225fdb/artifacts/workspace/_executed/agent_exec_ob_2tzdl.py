import pandas as pd, numpy as np, os, re
p=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(p+'/health_indicator_options.csv',dtype={'tractfips':str}); b=pd.read_csv(p+'/places_nyc_tracts.csv',dtype={'tractfips':str}); d=a.merge(b[['tractfips','countyname','totalpopulation','casthma_crude95ci','diabetes_crude95ci','geolocation']],on='tractfips',validate='one_to_one')
for name,col,ci in [('asthma','casthma_crudeprev','casthma_crude95ci'),('diabetes','diabetes_crudeprev','diabetes_crude95ci')]:
 vals=d[col]; cutoff=vals.quantile(.9); bounds=d[ci].str.extract(r'\(\s*([\d.]+),\s*([\d.]+)\s*\)').astype(float)
 in_top=vals>=cutoff
 crosses=(bounds[0] <= cutoff)&(bounds[1]>=cutoff)
 print(name,'threshold',cutoff,'topN',int(in_top.sum()),'CIs crossing cutoff total',int(crosses.sum()),'top with interval crossing',int((in_top&crosses).sum()), 'top lower above cutoff',int((in_top&(bounds[0]>cutoff)).sum()),'non-top upper above cutoff',int((~in_top&(bounds[1]>=cutoff)).sum()))
 print('CI missing',bounds.isna().any(axis=1).sum())
# validate FIPS/broad locations and geolocation parse range
print('borough counts',d.countyname.value_counts().to_dict())
print('geo missing',d.geolocation.isna().sum())
print('geo first/last',d.geolocation.head(2).tolist())
