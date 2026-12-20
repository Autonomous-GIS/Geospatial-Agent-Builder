import os, pandas as pd, json, subprocess, re
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
for n in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']:
 p=w/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
print('\nNOTE:')
print((w/'decision_note.md').read_text())
print('words regex',len(re.findall(r"\b[\w’'-]+\b",(w/'decision_note.md').read_text())))
df=pd.read_csv(w/'results.csv')
print('csv shape',df.shape,'county rows unique',len(df)==67 and df.county_fips.nunique()==67)
print('sums', {c:df[c].sum() for c in ['population_2024','all_facility_records','all_open_records','all_closed_records','all_known_capacity_records','all_unknown_capacity_records','all_recorded_known_beds','open_facility_records','open_known_capacity_records','open_unknown_capacity_records','open_recorded_known_beds','coordinate_county_mismatch_records']})
print('rate maxima',df[['all_recorded_known_beds_per_1000','open_recorded_known_beds_per_1000']].max().to_dict())
print('rank changes status',df.open_minus_all_rank_change.ne(0).sum(),df.open_minus_all_rank_change.abs().max())
print('unknown count coverage',df.loc[df.all_unknown_capacity_records.gt(0),['county_name','all_unknown_capacity_records','open_unknown_capacity_records']].to_dict('records'))
