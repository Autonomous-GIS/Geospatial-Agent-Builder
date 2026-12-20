import pandas as pd, os, json
base=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
a=pd.read_csv(os.path.join(base,'asthma_summary_a.csv')); b=pd.read_csv(os.path.join(base,'asthma_summary_b.csv')); p=pd.read_csv(os.path.join(base,'places_nyc_tracts.csv'))
for d in (a,b,p): d['tractfips']=d.tractfips.astype(str).str.zfill(11)
d=a.merge(b,on='tractfips',suffixes=('_a','_b'),validate='one_to_one').merge(p[['tractfips','countyname','totalpopulation','totalpop18plus','casthma_crudeprev','casthma_crude95ci']],on='tractfips',validate='one_to_one')
d['estimated_adult_asthma_count']=d.asthma_burden_value_a*d.totalpop18plus/100
d['rank_prevalence']=d.asthma_burden_value_a.rank(method='min',ascending=False).astype(int)
d['rank_supplied_B_allage']=d.asthma_burden_value_b.rank(method='min',ascending=False).astype(int)
d['rank_estimated_adult_count']=d.estimated_adult_asthma_count.rank(method='min',ascending=False).astype(int)
outcols=['tractfips','countyname','totalpopulation','totalpop18plus','asthma_burden_value_a','casthma_crude95ci','asthma_burden_value_b','estimated_adult_asthma_count','rank_prevalence','rank_supplied_B_allage','rank_estimated_adult_count']
outpath=os.path.join(w,'asthma_tract_comparison.csv')
d[outcols].to_csv(outpath,index=False)
print('artifact',outpath,'size',os.path.getsize(outpath))
print('top rates')
print(d.sort_values(['rank_prevalence','tractfips']).head(6)[['tractfips','countyname','totalpopulation','totalpop18plus','asthma_burden_value_a','casthma_crude95ci','estimated_adult_asthma_count','rank_prevalence','rank_estimated_adult_count']].to_string(index=False))
print('top adult case estimates')
print(d.sort_values('rank_estimated_adult_count').head(6)[['tractfips','countyname','totalpop18plus','asthma_burden_value_a','estimated_adult_asthma_count','rank_prevalence','rank_estimated_adult_count']].to_string(index=False))
print('summary checks', {'tract_rows':len(d),'all_A_matches_rate':bool((d.asthma_burden_value_a==d.casthma_crudeprev).all()),'max_B_formula_abs_error':float((d.asthma_burden_value_b-d.totalpopulation*d.asthma_burden_value_a/100).abs().max()),'sum_supplied_B':round(d.asthma_burden_value_b.sum(),1),'sum_adult_est':round(d.estimated_adult_asthma_count.sum(),1),'population':int(d.totalpopulation.sum()),'adult_pop':int(d.totalpop18plus.sum()),'prev_max':d.asthma_burden_value_a.max(),'prev_min':d.asthma_burden_value_a.min(),'B_max':d.asthma_burden_value_b.max(),'adult_est_max':d.estimated_adult_asthma_count.max()})
print('top10 overlap prevalence vs supplied B',len(set(d.nsmallest(10,'rank_prevalence').tractfips)&set(d.nsmallest(10,'rank_supplied_B_allage').tractfips)))
print('top10 overlap prevalence vs adult estimate',len(set(d.nsmallest(10,'rank_prevalence').tractfips)&set(d.nsmallest(10,'rank_estimated_adult_count').tractfips)))
# Task state compact factual record
state={
'objective':'Explain why supplied NYC tract asthma summaries rank different places highest and provide a defensible metric-specific comparison.',
'definitions':{'summary A':'Tract crude asthma prevalence percentage; exactly matches casthma_crudeprev.','summary B':'Summary A percentage × totalpopulation / 100; implied all-age-scaled expected count, not an observed count.','defensible count comparison':'For an adult asthma prevalence indicator, prevalence × totalpop18plus / 100, conditional on adult indicator and compatible population vintage. This remains a model-implied estimate, not a person-level count.'},
'method':'Validated one-to-one tract FIPS joins across all supplied tables. Compared prevalence ranks, supplied population-scaled B ranks, and adult-population-scaled expected count ranks.',
'inputs':[{'file':'asthma_summary_a.csv','date':'not supplied','units':'percent prevalence (inferred and verified by exact field match)','provenance':'provided input'},{'file':'asthma_summary_b.csv','date':'not supplied','units':'value verified as A × all-age tract population / 100','provenance':'provided input'},{'file':'places_nyc_tracts.csv','date':'not supplied','units':'crude asthma prevalence, all-age population, adult population (18+), confidence interval','provenance':'provided input'}],
'verified_evidence':{'all_three_files_tract_count':2231,'unique_tracts_and_full_key_match':True,'A_equals_crude_prevalence_all_tracts':True,'B_formula_max_abs_error':float((d.asthma_burden_value_b-d.totalpopulation*d.asthma_burden_value_a/100).abs().max()),'population_all_ages':int(d.totalpopulation.sum()),'population_18plus':int(d.totalpop18plus.sum()),'supplied_B_sum':float(d.asthma_burden_value_b.sum()),'adult_population_scaled_sum':float(d.estimated_adult_asthma_count.sum()),'tract_comparison_artifact':outpath},
'completed_operations':['Loaded supplied data','Checked key uniqueness and coverage','Validated A as prevalence and B as prevalence × all-age population','Calculated adult-denominator alternative and rankings','Saved tract-level auditable comparison CSV'],
'unresolved_assumptions':['Input files do not specify estimate year or population vintage; cannot verify temporal match.','The asthma indicator is treated as adult (18+) prevalence given casthma field and available adult denominator; confirm against source metadata before formal publication.','Count estimates assume within-tract prevalence applies to adult population and do not represent observed diagnosed persons.','CI overlap and rank uncertainty cannot be fully assessed without model covariance/joint inference.'],
'validation_gates':{'one_to_one_join':True,'all_tract_keys_matched':True,'prevalence_field_match':True,'B_formula_verified':True,'denominator_warning_documented':True,'source_period_verified':False,'uncertainty_of_rankings_fully_tested':False},
'next_action':'Report separate prevalence and approximate adult-count rankings, state period/denominator limitations, avoid a single unqualified highest-burden claim.'}
with open(os.path.join(w,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
