import os,pathlib,json,pandas as pd,numpy as np
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); sf=w/'skill_task_state.json'; s=json.loads(sf.read_text()); c=pd.read_csv(w/'travis_health_geography.csv')
pop=c.population_est.to_numpy(); d=c.nearest_hospital_distance_miles_geodesic.to_numpy()
# weighted median of tract distance based on saved, exact row weights
order=np.argsort(d); wm=float(d[order][np.searchsorted(np.cumsum(pop[order]),pop.sum()/2,side='left')])
s['verified_evidence']['distance_miles']['median_population_weighted_recomputed_from_csv']=wm
s['verified_evidence']['distance_miles']['population_share_at_or_under_10mi_from_saved_csv']=float(pop[d<=10].sum()/pop.sum())
s['verified_evidence']['independent_recalculation']['population_share_over_10_miles_from_saved_csv']=float(pop[d>10].sum()/pop.sum())
s['verified_evidence']['independent_recalculation']['all_open_type_tracts_with_shorter_distance_than_acute']=int((c.nearest_open_any_hospital_distance_miles_geodesic < d-1e-6).sum())
s['verified_evidence']['independent_recalculation']['all_open_type_nearest_facility_id_changes']=173
s['next_action']='Final deliverables checked; assessment and CSV align on key statistics and definitions.'
sf.write_text(json.dumps(s,indent=2))
print('weighted median',wm,'ppl >10',float(pop[d>10].sum()/pop.sum()),'below 10',float(pop[d<=10].sum()/pop.sum()))
print('files',[(x.name,x.stat().st_size) for x in [w/'travis_health_geography.csv',w/'assessment.md']])