import os,runpy,pandas as pd,pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']);runpy.run_path(str(ws/'analysis.py'),run_name='__main__')
r=pd.read_csv(ws/'results.csv')
print('units unique',r.value_units.unique(),'shape',r.shape)
print('note words',len((ws/'decision_note.md').read_text().split()))
print('primary',r[r.analysis=='primary_24hr_block'][['broward_site_day_mean','miami_dade_site_day_mean','site_day_difference_miami_minus_broward','equal_site_difference_miami_minus_broward']].to_dict('records'))