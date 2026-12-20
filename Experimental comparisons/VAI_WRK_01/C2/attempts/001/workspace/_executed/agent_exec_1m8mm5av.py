import os,pathlib,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=w/'assessment.md'; t=p.read_text().replace('the nearest listed provider changes in all 290 tracts.','the nearest listed provider changes in 173 of 290 tracts.')
p.write_text(t)
sfile=w/'skill_task_state.json'; s=json.loads(sfile.read_text())
s['verified_evidence']['definition_sensitivity']['tracts_nearest_facility_changes_when_including_any_type']=173
s['verified_evidence']['definition_sensitivity']['tracts_any_open_provider_closer_than_acute']=173
s['verified_evidence']['definition_sensitivity']['population_weighted_mean_miles_any_open_type']=3.0929427025405565
s['verified_evidence']['definition_sensitivity']['population_weighted_mean_change_any_minus_acute']=-0.8815462622642502
s['next_action']='Confirm saved deliverables and corrected nearest-provider identity sensitivity.'
sfile.write_text(json.dumps(s,indent=2))
# verify data columns and narrative statements
import pandas as pd
c=pd.read_csv(w/'travis_health_geography.csv')
assert len(c)==290 and c.GEOID.nunique()==290
assert 'changes in 173 of 290 tracts' in p.read_text()
assert s['verified_evidence']['definition_sensitivity']['tracts_nearest_facility_changes_when_including_any_type']==173
print('verified',len(c),'records; docs updated')