import os,pandas as pd,pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=pd.read_csv(ws/'results.csv')
print('files',[(x,(ws/x).exists()) for x in ['results.csv','decision_note.md','analysis.py']])
print('csv rows/cols',r.shape,'analysis categories',r.analysis.value_counts().to_dict())
print(r[r.analysis=='input_audit'].notes.iloc[0])
print('primary csv row',r[r.analysis=='primary_24hr_block'][['broward_dates','miami_dade_dates','broward_site_days','miami_dade_site_days','site_day_difference_miami_minus_broward','equal_site_difference_miami_minus_broward']].to_dict('records'))
print('note words',len((ws/'decision_note.md').read_text().split()))