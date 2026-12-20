import os,pandas as pd, pathlib,py_compile
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); py_compile.compile(str(w/'analysis.py'),doraise=True)
r=pd.read_csv(w/'results.csv')
print('results rows',len(r),'durations',r.sample_duration.value_counts().to_dict(),'availability',r[r.indicator=='availability'][['sample_duration','county','note']].to_dict('records'))
print('primary differences',r[(r.sample_duration=='24-HR BLK AVG')&(r.county=='Harris minus Travis')][['indicator','mean_ug_m3']].to_dict('records'))
print('artifacts exist',[(f,(w/f).exists(),(w/f).stat().st_size) for f in ['results.csv','decision_note.md','analysis.py']])