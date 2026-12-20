import pandas as pd,numpy as np,os,re,json
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'places_nyc_tracts.csv'))
thresholds={'casthma_crudeprev':D.casthma_crudeprev.quantile(.8),'diabetes_crudeprev':D.diabetes_crudeprev.quantile(.8)}
A=D.casthma_crudeprev>=thresholds['casthma_crudeprev']; B=D.diabetes_crudeprev>=thresholds['diabetes_crudeprev']
D['asthma_high']=A; D['diabetes_high']=B
D['group']=np.select([A&B,A&~B,B&~A],['Both','Asthma only','Diabetes only'],default='Neither')
print('thresholds',thresholds)
print('by borough')
out=D.groupby('countyname').agg(tracts=('tractfips','size'), asthma_high=('asthma_high','sum'), diabetes_high=('diabetes_high','sum'),both=('group',lambda s:(s=='Both').sum()),asthma_only=('group',lambda s:(s=='Asthma only').sum()),diabetes_only=('group',lambda s:(s=='Diabetes only').sum()),mean_asthma=('casthma_crudeprev','mean'),mean_diabetes=('diabetes_crudeprev','mean')).sort_values('tracts',ascending=False)
for col in ['asthma_high','diabetes_high','both','asthma_only','diabetes_only']:
 out[col+'_pct']=out[col]/out.tracts*100
print(out.round(1).to_string())
# q90 and q75 metrics detailed Jaccard etc
for q in [.75,.8,.9]:
 ca=D.casthma_crudeprev.quantile(q); cd=D.diabetes_crudeprev.quantile(q)
 a=D.casthma_crudeprev>=ca; b=D.diabetes_crudeprev>=cd
 nA=a.sum();nB=b.sum();both=(a&b).sum()
 print('q',q,'thresholds',ca,cd,'n',nA,nB,'both',both,'asthma share overlapped',round(100*both/nA,1),'diab share overlapped',round(100*both/nB,1),'jaccard',round(100*both/(nA+nB-both),1),'discordant total',int((a^b).sum()))
# Confidence intervals crossing cutoffs; parse and relevant counts
for var,civar in [('casthma_crudeprev','casthma_crude95ci'),('diabetes_crudeprev','diabetes_crude95ci')]:
 def pair(s):
  nums=re.findall(r'-?\d+(?:\.\d+)?',str(s));return [float(nums[0]),float(nums[1])] if len(nums)>=2 else [np.nan,np.nan]
 bounds=np.array([pair(v) for v in D[civar]])
 cut=thresholds[var]; high=D[var]>=cut
 crossing=(bounds[:,0]<=cut)&(bounds[:,1]>=cut)
 print(var,'CI spans point-estimate threshold:',int(crossing.sum()),'/',len(D),'high flag lower CI <= threshold:',int((high&(bounds[:,0]<=cut)).sum()),'/',int(high.sum()),'nonhigh upper CI >= threshold:',int((~high&(bounds[:,1]>=cut)).sum()),'/',int((~high).sum()),'median CI width',np.median(bounds[:,1]-bounds[:,0]))
# top 15 highest borough mismatch average values & ranges and focal outliers
for grp in ['Asthma only','Diabetes only']:
 t=D[D.group==grp]
 print(grp,'count',len(t),'mean/median asthma diab',t[['casthma_crudeprev','diabetes_crudeprev']].mean().round(2).to_dict(),t[['casthma_crudeprev','diabetes_crudeprev']].median().round(2).to_dict())
 print('by borough',t.countyname.value_counts().to_dict())
