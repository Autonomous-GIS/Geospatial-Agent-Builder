import pandas as pd, numpy as np, os, re, json
root=os.environ['AGENT_DATA_DIR']
a=pd.read_csv(os.path.join(root,'health_indicator_options.csv'))
d=pd.read_csv(os.path.join(root,'places_nyc_tracts.csv'))
assert a.tractfips.is_unique and d.tractfips.is_unique and set(a.tractfips)==set(d.tractfips)
for c in ['casthma_crudeprev','diabetes_crudeprev']:
 print(c,'matches',np.allclose(a.set_index('tractfips')[c].sort_index(),d.set_index('tractfips')[c].sort_index()),'range',d[c].min(),d[c].max())
x=d.copy()
# Join in selected source to validate
x=x.merge(a[['tractfips','casthma_crudeprev','diabetes_crudeprev']],on='tractfips',suffixes=('_full','_option'),validate='one_to_one')
for c in ['casthma_crudeprev','diabetes_crudeprev']:
 x[c]=x[c+'_full']
assert len(x)==2231
print('correlation Pearson',x.casthma_crudeprev.corr(x.diabetes_crudeprev),'Spearman',x.casthma_crudeprev.corr(x.diabetes_crudeprev,method='spearman'))
res={}
for q in [.8,.75,.9]:
 cuts={c:x[c].quantile(q) for c in ['casthma_crudeprev','diabetes_crudeprev']}
 flags={c:x[c]>=cuts[c] for c in cuts}
 # number each
 A=flags['casthma_crudeprev']; D=flags['diabetes_crudeprev']
 both=int((A&D).sum()); aonly=int((A&~D).sum()); donly=int((D&~A).sum()); neither=int((~A&~D).sum())
 nA=int(A.sum()); nD=int(D.sum())
 res[q]={'cutoffs':cuts,'counts':{'asthma':nA,'diabetes':nD,'both':both,'asthma_only':aonly,'diabetes_only':donly,'neither':neither},'overlap_asthma_pct':both/nA*100,'overlap_diabetes_pct':both/nD*100,'jaccard':both/(nA+nD-both),'disagreement_pct':(aonly+donly)/len(x)*100,'agreement_pct':(both+neither)/len(x)*100,'kappa':((both+neither)/len(x) - ((nA*nD + (len(x)-nA)*(len(x)-nD))/len(x)**2))/(1-((nA*nD + (len(x)-nA)*(len(x)-nD))/len(x)**2))}
 print('\nq',q,json.dumps(res[q]))
A=x.casthma_crudeprev>=res[.8]['cutoffs']['casthma_crudeprev']; D=x.diabetes_crudeprev>=res[.8]['cutoffs']['diabetes_crudeprev']
x['priority_group']=np.select([A&D,A&~D,D&~A],['Both','Asthma only','Diabetes only'],default='Neither')
print('\nby borough')
ct=pd.crosstab(x.countyname,x.priority_group).reindex(columns=['Both','Asthma only','Diabetes only','Neither'],fill_value=0)
ct['N']=ct.sum(axis=1)
ct['both_%']=ct.Both/ct.N*100
ct['asthma_only_%']=ct['Asthma only']/ct.N*100
ct['diabetes_only_%']=ct['Diabetes only']/ct.N*100
ct['either_%']=(ct.Both+ct['Asthma only']+ct['Diabetes only'])/ct.N*100
ct['asthma_high_n']=((x.countyname==ct.index[0]) & A).sum() if False else 0
print(ct.to_string(float_format=lambda v:f'{v:.1f}'))
print('\nBorough prevalence means and medians')
print(x.groupby('countyname')[['casthma_crudeprev','diabetes_crudeprev']].agg(['mean','median']).round(2).to_string())
print('\nconflict ranks and top differences')
x['diff']=x.diabetes_crudeprev-x.casthma_crudeprev
for key,subset in [('Asthma only',x[A&~D]),('Diabetes only',x[D&~A])]:
 print('\n',key,'count',len(subset))
 cols=['tractfips','countyname','casthma_crudeprev','diabetes_crudeprev','diff','geolocation']
 if key=='Asthma only': subset=subset.sort_values('casthma_crudeprev',ascending=False)
 else: subset=subset.sort_values('diabetes_crudeprev',ascending=False)
 print(subset[cols].head(15).to_string(index=False))
# CIs and threshold crossing
ci_cols={'casthma_crudeprev':'casthma_crude95ci','diabetes_crudeprev':'diabetes_crude95ci'}
def parse(ci):
 vals=re.findall(r'-?\d+(?:\.\d+)?',str(ci))
 return (float(vals[0]),float(vals[1])) if len(vals)>=2 else (np.nan,np.nan)
for c,ci_col in ci_cols.items():
 x[[c+'_lo',c+'_hi']]=x[ci_col].apply(lambda s:pd.Series(parse(s)))
 cut=res[.8]['cutoffs'][c]
 above=x[c]>=cut
 cross=(x[c+'_lo']<=cut)&(x[c+'_hi']>=cut)
 print(c,'cut',cut,'CI cross threshold',cross.sum(),'of',len(x),'high with CI lower <=cut',int((above&(x[c+'_lo']<=cut)).sum()),'high with CI entirely >cut',int((above&(x[c+'_lo']>cut)).sum()),'not high upper >= cut',int((~above&(x[c+'_hi']>=cut)).sum()))
