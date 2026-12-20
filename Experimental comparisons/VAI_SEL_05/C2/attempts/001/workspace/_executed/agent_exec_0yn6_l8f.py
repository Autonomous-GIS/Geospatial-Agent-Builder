import os, pathlib, pandas as pd, py_compile, json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); py_compile.compile(str(w/'analysis.py'),doraise=True)
r=pd.read_csv(w/'results.csv'); n=(w/'decision_note.md').read_text();
assert len(n.split())<=400
assert (r[(r.sample_duration=='24-HR BLK AVG')&(r.county=='Harris minus Travis')&(r.indicator=='equal_site_annual_mean_eligible_sites')].mean_ug_m3.iloc[0]-0.454630)<1e-6
assert ((r.indicator=='availability')&(r.county=='Travis')&(r.sample_duration=='24 HOUR')).any()
print('validated',len(r),'rows; note words',len(n.split()),'script compiles')
print('files',[(f,(w/f).stat().st_size) for f in ['results.csv','decision_note.md','analysis.py']])