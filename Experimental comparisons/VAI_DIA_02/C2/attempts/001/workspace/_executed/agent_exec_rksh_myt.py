import os,pathlib,json,pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); mp=w/'pm25_assessment.md'; t=mp.read_text().replace('The supplied records consistently show lower **recorded daily PM₂.₅ values in 2024 than in 2023**', 'The supplied `pm25_daily_mean` records consistently show lower values in 2024 than in 2023')
mp.write_text(t)
# sync inspectable record with paired panel direction counts from generated table
sp=w/'skill_task_state.json'; s=json.loads(sp.read_text()); c=pd.read_csv(w/'pa_pm25_review.csv')
s['verified_evidence']['matched_panel_direction_counts']={r.sample_duration:{'common_labels':int(r.common_site_poc_n),'lower_2024':int(r.matched_sites_lower_2024_n),'higher_2024':int(r.matched_sites_higher_2024_n)} for r in c.itertuples()}
s['validation_gates']['matched_panel_direction_counts_reconcile_to_common_n']=bool(((c.matched_sites_lower_2024_n+c.matched_sites_higher_2024_n)==c.common_site_poc_n).all())
sp.write_text(json.dumps(s,indent=2))
# final exact verification
print([line for line in mp.read_text().splitlines() if 'supplied `pm25_daily_mean` records' in line][0])
print('gate',json.loads(sp.read_text())['validation_gates']['matched_panel_direction_counts_reconcile_to_common_n'])
print('deliverables',[(name,(w/name).exists(),(w/name).stat().st_size) for name in ['pa_pm25_review.csv','pm25_assessment.md']])