import os,pandas as pd
W=os.environ['AGENT_WORKSPACE']; r=pd.read_csv(W+'/results.csv'); note=open(W+'/decision_note.md').read()
print('files',[(x,os.path.getsize(W+'/'+x)) for x in ['results.csv','decision_note.md','analysis.py']])
print('note words',len(note.split()),'csv rows',len(r),'columns',r.columns.tolist(),'nan values',r.value.isna().sum())
print(note)
print('\nPM metrics:'); print(r[r.metric.str.contains('pm25|daily_records|site_days')][['metric','value','unit']].to_string(index=False))
print('\nCoverage:'); print(r[r.metric.str.contains('within_[15]km|within_10km')][['metric','value','unit']].to_string(index=False))