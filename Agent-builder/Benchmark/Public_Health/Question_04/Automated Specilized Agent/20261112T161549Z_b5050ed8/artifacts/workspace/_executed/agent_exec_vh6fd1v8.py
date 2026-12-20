import pandas as pd, numpy as np, os, json
base=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
a=pd.read_csv(os.path.join(base,'asthma_summary_a.csv'))
b=pd.read_csv(os.path.join(base,'asthma_summary_b.csv'))
p=pd.read_csv(os.path.join(base,'places_nyc_tracts.csv'))
# keep key strings to preserve identifier format (all 11 digits)
for d in (a,b,p): d['tractfips']=d.tractfips.astype(str).str.zfill(11)
d=a.merge(b,on='tractfips',suffixes=('_a','_b'),validate='one_to_one').merge(p[['tractfips','countyname','totalpopulation','casthma_crudeprev','casthma_crude95ci']],on='tractfips',validate='one_to_one')
d['burden_from_A_pop']=d.asthma_burden_value_a*d.totalpopulation/100
d['burden_expected_prev']=d.casthma_crudeprev*d.totalpopulation/100
d['diff_B_expected']=d.asthma_burden_value_b-d.burden_expected_prev
print('coverage:',len(a),len(b),len(p),'keys exact',set(a.tractfips)==set(b.tractfips)==set(p.tractfips))
print('A vs PLACES exact equality count:',(d.asthma_burden_value_a==d.casthma_crudeprev).sum(),'max diff', (d.asthma_burden_value_a-d.casthma_crudeprev).abs().max())
print('B vs prevalence*pop/100 max err',d.diff_B_expected.abs().max(),'sum B',d.asthma_burden_value_b.sum(),'sum population',d.totalpopulation.sum(),'weighted prev',d.asthma_burden_value_b.sum()/d.totalpopulation.sum()*100)
print('correlations A vs B:',d.asthma_burden_value_a.corr(d.asthma_burden_value_b),'A vs population',d.asthma_burden_value_a.corr(d.totalpopulation))
for col in ['asthma_burden_value_a','asthma_burden_value_b']:
 print('\nTOP',col)
 print(d.nlargest(15,col)[['tractfips','countyname','totalpopulation','casthma_crudeprev','asthma_burden_value_a','asthma_burden_value_b']].to_string(index=False))
print('\nrank details for all top values')
d['rank_prev']=d.asthma_burden_value_a.rank(method='min',ascending=False).astype(int)
d['rank_count']=d.asthma_burden_value_b.rank(method='min',ascending=False).astype(int)
print('spearman',d[['rank_prev','rank_count']].corr(method='spearman').iloc[0,1])
print('top10 overlap',set(d.nlargest(10,'asthma_burden_value_a').tractfips)&set(d.nlargest(10,'asthma_burden_value_b').tractfips))
print('top 10 each names and ranks cross')
print(d.sort_values('rank_prev').head(10)[['tractfips','countyname','totalpopulation','asthma_burden_value_a','asthma_burden_value_b','rank_prev','rank_count']].to_string(index=False))
print('\nB top10')
print(d.sort_values('rank_count').head(10)[['tractfips','countyname','totalpopulation','asthma_burden_value_a','asthma_burden_value_b','rank_prev','rank_count']].to_string(index=False))
# save factual record
state={"objective":"Explain disagreement between supplied NYC census-tract asthma summaries and provide defensible comparison.","definitions":{"summary_a":"asthma_burden_value interpreted as area-level crude asthma prevalence (%) after direct match to PLACES casthma_crudeprev; not count","summary_b":"asthma_burden_value interpreted as prevalence percentage multiplied by tract total population / 100; modeled/implied estimated number, not observed case count","support":"2,231 NYC census tracts, tract FIPS 11-digit IDs"},"method":"One-to-one tract FIPS join; compare prevalence ranking with population-scaled estimated burden ranking; validate against source prevalence and population.","inputs":[{"file":"asthma_summary_a.csv","date":"not present in file","units":"values match percent prevalence, likely percentage points","provenance":"user-supplied"},{"file":"asthma_summary_b.csv","date":"not present in file","units":"estimated persons","provenance":"user-supplied"},{"file":"places_nyc_tracts.csv","date":"not present in file","units":"tract population and crude asthma prevalence (%)","provenance":"user-supplied"}],"verified_evidence":{"coverage":"2,231 rows each; unique tract keys; complete key set match","a_matches_casthma_crudeprev":bool((d.asthma_burden_value_a==d.casthma_crudeprev).all()),"b_matches_prev_times_population":bool(d.diff_B_expected.abs().max()<1e-6),"max_formula_error":float(d.diff_B_expected.abs().max()),"computed_file":"not saved"},"operations_completed":["loaded all three CSVs","validated tract key coverage and uniqueness","compared summary A to crude asthma prevalence field","tested summary B against population-scaled prevalence","computed top tract comparisons and ranking overlap"],"unresolved_assumptions":["Supplied files do not state estimate year/period, case definition details, or release metadata; do not assign one.","Summary B represents modeled/implied cases from prevalence times total population, not independently observed or diagnosed case counts.","Crude prevalence is not age-standardized; broad 'burden' can mean either rate or count."],"validation_gates":{"one_to_one_join":True,"coverage_match":True,"denominator_consistent":True,"source_period_available":False,"confidentiality_review_needed_for_publication":True},"next_action":"Report metric-specific rankings with clearly labeled population scaling and caveats."}
with open(os.path.join(w,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
