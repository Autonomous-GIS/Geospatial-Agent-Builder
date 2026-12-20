import os,json,pandas as pd
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'results.csv'); r=pd.read_csv(p,dtype={'GEOID':str})
checks={
 '495 rows and unique GEOID':len(r)==495 and r.GEOID.nunique()==495,
 'all King County GEOIDs':r.GEOID.str.startswith('53033').all(),
 'ACS population complete':r.total_population_est.notna().all(),
 'facility count reconciles beds known+missing':all((r[f'open_hospitals_{x}km']==r[f'facilities_with_beds_{x}km']+r[f'facilities_missing_beds_{x}km']).all() for x in (5,10,20)),
 'only zero-pop tract rate null':r.known_beds_per_10000_10km.isna().sum()==1 and (r.loc[r.known_beds_per_10000_10km.isna(),'total_population_est']==0).all(),
 'rank flags missing where ineligible':r.loc[~r.capacity_screen_eligible_10km,'low_known_bed_rate_bottom_quartile_10km'].isna().all(),
 'threshold eligible flag count':int((r.low_known_bed_rate_bottom_quartile_10km==True).sum())==112,
 'note under 400 words':len(open(os.path.join(w,'decision_note.md')).read().split())<=400,
}
print(checks)
print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['results.csv','decision_note.md','analysis.py']])
# Update inspectable task record
sp=os.path.join(w,'skill_task_state.json'); state=json.load(open(sp))
state['verified_evidence'].update({'WA_OPEN_with_valid_coordinates':124,'WA_OPEN_missing_beds':10,'King_OPEN_missing_beds':4,'county_tract_population_total':2287171,'10km_eligible_tracts':448,'10km_bottom_quartile_threshold_beds_per_10000':808.24871675,'10km_bottom_quartile_tracts_flagged':112,'tracts_with_10km_missing_bed_listing':287,'tracts_with_no_10km_OPEN_facility':22,'tracts_with_nearby_facility_but_no_known_beds':24,'zero_population_tracts':1,'5_10km_bottom_quartile_overlap':37,'10_20km_bottom_quartile_overlap':54})
state['artifacts']=['analysis.py','results.csv','decision_note.md']
state['completed_operations'] += ['Computed straight-line distances and 5/10/20-km indicators; ranked eligible tract bed rates; wrote all deliverables.', 'Validated output coverage, GEOID uniqueness, population join completeness, count reconciliation, undefined rate handling and note word limit.']
state['validation_results']=checks
state['next_action']='Deliver results.csv, decision_note.md and analysis.py; retain explicit caveats on screening radius and bed/population interpretation.'
json.dump(state,open(sp,'w'),indent=2)
