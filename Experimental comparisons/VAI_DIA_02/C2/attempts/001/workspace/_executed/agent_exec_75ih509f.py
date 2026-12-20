import os, pathlib, pandas as pd, json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for n in ['pa_pm25_review.csv','pm25_assessment.md','skill_task_state.json']:
 p=w/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
x=pd.read_csv(w/'pa_pm25_review.csv')
print(x[['sample_duration','matched_sites_lower_2024_n','matched_sites_higher_2024_n','mean_change_pct','median_difference_2024_minus_2023','records_2023','records_2024','dates_with_records_2023','dates_with_records_2024']].to_string(index=False))
print('csv headers',pd.read_csv(w/'pa_pm25_review.csv',nrows=0).columns.tolist())
print('md key claims lines')
for line in (w/'pm25_assessment.md').read_text().splitlines():
 if 'matched site/POC panel showed' in line or '2023 monthly record counts' in line or 'There are 149' in line: print(line)
