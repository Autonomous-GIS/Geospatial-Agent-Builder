import pandas as pd, os, numpy as np, json
base=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
a=pd.read_csv(os.path.join(base,'asthma_summary_a.csv')); b=pd.read_csv(os.path.join(base,'asthma_summary_b.csv')); p=pd.read_csv(os.path.join(base,'places_nyc_tracts.csv'))
for d in (a,b,p): d['tractfips']=d.tractfips.astype(str).str.zfill(11)
d=a.merge(b,on='tractfips',suffixes=('_a','_b')).merge(p[['tractfips','countyname','totalpopulation','totalpop18plus','casthma_crudeprev','casthma_crude95ci']],on='tractfips')
d['adult_est']=d.asthma_burden_value_a*d.totalpop18plus/100
d['adult_rank']=d.adult_est.rank(method='min',ascending=False).astype(int)
d['countall_rank']=d.asthma_burden_value_b.rank(method='min',ascending=False).astype(int)
d['prev_rank']=d.asthma_burden_value_a.rank(method='min',ascending=False).astype(int)
print('age pop totals',d.totalpopulation.sum(),d.totalpop18plus.sum(), 'adult fraction',d.totalpop18plus.sum()/d.totalpopulation.sum())
print('adult est total',d.adult_est.sum(), 'adult weighted prev',d.adult_est.sum()/d.totalpop18plus.sum()*100)
print('summary B top ten:')
print(d.sort_values('countall_rank').head(10)[['tractfips','countyname','totalpopulation','totalpop18plus','asthma_burden_value_a','asthma_burden_value_b','adult_est','prev_rank','countall_rank','adult_rank']].to_string(index=False))
print('\nAdult count top 12:')
print(d.sort_values('adult_rank').head(12)[['tractfips','countyname','totalpopulation','totalpop18plus','asthma_burden_value_a','casthma_crude95ci','adult_est','prev_rank','adult_rank','countall_rank']].to_string(index=False))
print('\nPrevalence top 12:')
print(d.sort_values('prev_rank').head(12)[['tractfips','countyname','totalpopulation','totalpop18plus','asthma_burden_value_a','casthma_crude95ci','adult_est','prev_rank','adult_rank','countall_rank']].to_string(index=False))
print('overlap top 10 prevalence, adult case est',set(d.nsmallest(10,'prev_rank').tractfips)&set(d.nsmallest(10,'adult_rank').tractfips))
print('prevalence max row:', d.loc[d.asthma_burden_value_a.idxmax(),['tractfips','countyname','totalpopulation','totalpop18plus','asthma_burden_value_a','casthma_crude95ci','adult_est','prev_rank','adult_rank','countall_rank']].to_dict())
print('B vs adult count ratio median', (d.asthma_burden_value_b/d.adult_est).median(), 'minmax', (d.asthma_burden_value_b/d.adult_est).min(), (d.asthma_burden_value_b/d.adult_est).max())
# update record
statepath=os.path.join(w,'skill_task_state.json'); st=json.load(open(statepath)); st['definitions']['summary_b'] += "; validation shows it uses all-age totalpopulation, while a defensible adult asthma count approximation uses totalpop18plus if casthma is the standard adult asthma indicator"; st['method'] += "; additionally estimated adult case burden as crude prevalence (%) × adult (18+) population / 100, without treating it as observed cases"; st['verified_evidence'].update({'adult_population_total':int(d.totalpop18plus.sum()),'all_age_population_total':int(d.totalpopulation.sum()),'adult_population_scaled_estimate_total':float(d.adult_est.sum()),'adult_estimation_formula':'summary A prevalence × totalpop18plus / 100','top_prevalence_tract':str(d.loc[d.asthma_burden_value_a.idxmax(),'tractfips']),'top_adult_estimated_count_tract':str(d.loc[d.adult_est.idxmax(),'tractfips'])}); st['completed_operations'].append('tested adult denominator option using totalpop18plus, since casthma is an adult prevalence measure'); st['unresolved_assumptions'].append('Adult count is an approximation from an area-level modeled prevalence and adult population; it is not a count of identified persons and should not be presented as observed cases.'); json.dump(st,open(statepath,'w'),indent=2)
