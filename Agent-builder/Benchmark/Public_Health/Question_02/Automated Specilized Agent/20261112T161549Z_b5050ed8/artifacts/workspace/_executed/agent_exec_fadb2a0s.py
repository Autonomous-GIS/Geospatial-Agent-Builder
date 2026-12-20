import pandas as pd, numpy as np, os, json
w=os.environ['AGENT_WORKSPACE']; d=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'places_nyc_tracts.csv'))
ca=d.casthma_crudeprev.quantile(.8); cd=d.diabetes_crudeprev.quantile(.8)
d['asthma_high']=d.casthma_crudeprev>=ca
d['diabetes_high']=d.diabetes_crudeprev>=cd
d['priority_group']=np.select([d.asthma_high&d.diabetes_high,d.asthma_high&~d.diabetes_high,d.diabetes_high&~d.asthma_high],['Both','Asthma only','Diabetes only'],default='Neither')
map_borough={'Bronx':'Bronx','Kings':'Brooklyn','New York':'Manhattan','Queens':'Queens','Richmond':'Staten Island'}
d['borough']=d.countyname.map(map_borough)
# validation checks
assert len(d)==2231 and d.tractfips.is_unique and d[['asthma_high','diabetes_high']].notna().all().all() and d.borough.notna().all()
assert d.priority_group.value_counts().to_dict()=={'Neither':1605,'Diabetes only':175,'Asthma only':170,'Both':281}
assert int(d.asthma_high.sum())==451 and int(d.diabetes_high.sum())==456
summary=d.groupby('borough').agg(tracts=('tractfips','size'),asthma_high=('asthma_high','sum'),diabetes_high=('diabetes_high','sum'),both=('priority_group',lambda s:(s=='Both').sum()),asthma_only=('priority_group',lambda s:(s=='Asthma only').sum()),diabetes_only=('priority_group',lambda s:(s=='Diabetes only').sum())).reset_index()
for col in ['asthma_high','diabetes_high','both','asthma_only','diabetes_only']:
 summary[col+'_pct']=100*summary[col]/summary.tracts
summary.to_csv(os.path.join(w,'nyc_tract_priority_by_borough.csv'),index=False)
cols=['tractfips','borough','casthma_crudeprev','casthma_crude95ci','diabetes_crudeprev','diabetes_crude95ci','asthma_high','diabetes_high','priority_group','totalpopulation','totalpop18plus','geolocation']
d[cols].to_csv(os.path.join(w,'nyc_tract_priority_flags.csv'),index=False)
# state update
p=os.path.join(w,'skill_task_state.json'); s=json.load(open(p))
s['selected_method'] += ' High threshold: >= separate citywide 80th percentiles, retaining ties; this is a relative screening rule, not official policy. Also compared 75th/90th percentile thresholds.'
s['verified_evidence']=[
 {'finding':'Both inputs have 2,231 unique matching tract FIPSs; no missing values in the selected prevalence fields; asthma and diabetes values in the options CSV exactly match the full tract table. Counties cover the five NYC boroughs. Geolocation is POINT geometry.'},
 {'finding':'Citywide 80th-percentile thresholds: asthma 11.8%, diabetes 14.6%; flags: 451 asthma, 456 diabetes, 281 both, 170 asthma-only, 175 diabetes-only, 1,605 neither. Pearson r=0.514; Spearman rho=0.504; Jaccard=0.449.'},
 {'finding':'Borough counts: Bronx 174 both/47 asthma-only/26 diabetes-only; Brooklyn 75/112/30; Queens 18/6/92; Manhattan 8/4/22; Staten Island 6/1/5.'},
 {'finding':'Sensitivity: at 75th-percentile thresholds Jaccard 46.6%, high-set overlap 63.4-63.8%; at 90th percentile Jaccard 37.5%, overlap 53.7-55.4%.'},
 {'finding':'Supplied 95% CI ranges include the point-estimate 80th-percentile cutpoint for 710 asthma and 526 diabetes tract estimates; the threshold is data-derived, so this is a descriptive caution, not formal classification inference.'}
]
s['completed_operations']=['Checked inputs and exact field agreement; calculated tract-level correlations and top-quantile flags; compared threshold sensitivity; summarized concordant and discordant flags by borough; checked interval overlap with cutoffs; validated count reconciliation; exported tract flags and borough summary.']
s['verified_evidence'] += [{'artifact':'nyc_tract_priority_by_borough.csv'},{'artifact':'nyc_tract_priority_flags.csv'}]
s['unresolved_assumptions'] += ['Top-20% tiers are relative screening categories; intended policy threshold is not supplied.','No tract polygons or neighborhood crosswalk provided, so geographic differences are summarized by borough; supplied locations are points.']
s['validation_gates']=['PASS: 2,231 unique tract FIPSs in each input, sets match, indicator values exactly agree across files.','PASS: borough flag counts sum to citywide totals; priority groups total 2,231.','PASS: no missing selected prevalence values; prevalence values and point geolocation exist.','LIMIT: no temporal vintage/source-method metadata; no tract polygons or neighborhood assignment crosswalk.','LIMIT: point estimates and provided 95% CI do not resolve probability of crossing a data-derived threshold.']
s['next_action']='Report relative top-quintile agreement, borough discordance and measurement limits; do not describe these two disease indicators as overall need.'
json.dump(s,open(p,'w'),indent=2)
print(summary.to_string(index=False))
print('saved',os.path.join(w,'nyc_tract_priority_by_borough.csv'),os.path.join(w,'nyc_tract_priority_flags.csv'))
print('priority groups',d.priority_group.value_counts().to_dict())