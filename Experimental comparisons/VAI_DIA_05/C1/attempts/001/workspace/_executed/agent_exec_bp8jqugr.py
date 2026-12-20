import os, subprocess, pandas as pd, json, hashlib
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); dat=Path(os.environ['AGENT_DATA_DIR'])
files=['analysis.py','results.csv','decision_note.md']
print('outputs', {n:(ws/n).exists() and (ws/n).stat().st_size for n in files})
res=pd.read_csv(ws/'results.csv')
note=(ws/'decision_note.md').read_text()
print('note_words',len(note.split()),'csv_rows',len(res),'columns',res.columns.tolist())
print('target definitions/counts')
print(res[(res.group=='summary') & (res.measure=='equal-site mean of site means')][['county','value','detail']].to_string(index=False))
print('site medians')
print(res[(res.group=='summary') & (res.measure=='equal-site mean of site medians')][['county','value','detail']].to_string(index=False))
print('location polygon checks',res[(res.group=='coverage') & (res.measure=='all-series locations inside assigned polygon')][['county','value','detail']].to_dict('records'))
print('sensitivity',res[res.group=='sensitivity'][['measure','county','value','detail']].to_dict('records'))
print('all inputs',pd.read_csv(dat/'pm25_daily.csv', usecols=['date_local','units']).date_local.agg(['min','max']).to_dict())
print('unit values',pd.read_csv(dat/'pm25_daily.csv',usecols=['units']).units.value_counts().to_dict())
r=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True)
print('rerun status',r.returncode, r.stdout.splitlines()[0] if r.stdout else '', r.stderr[:300])