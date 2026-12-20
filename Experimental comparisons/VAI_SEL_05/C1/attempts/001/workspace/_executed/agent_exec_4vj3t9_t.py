from pathlib import Path
import os,pandas as pd,json,subprocess,sys
w=Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(w/'results.csv')
assert all((w/f).is_file() for f in ['results.csv','decision_note.md','analysis.py'])
assert len((w/'decision_note.md').read_text().split())<=400
sel=r[(r.summary_method=='equal_site_mean_min300_days_10months')&(r.sample_duration=='1 HOUR')].set_index('county')
assert abs(sel.loc['Harris','value']-10.584544)<1e-5 and abs(sel.loc['Travis','value']-10.053091)<1e-5
assert abs(sel.loc['Harris','harris_minus_travis']-.531453)<1e-5
print('rows',len(r),'site-level rows',sum(r.summary_method=='site_annual_mean'),'words',len((w/'decision_note.md').read_text().split()))
print('csv bytes',(w/'results.csv').stat().st_size,'script bytes',(w/'analysis.py').stat().st_size)
print('primary',sel[['value','n_sites','min_days_per_site','max_days_per_site','harris_minus_travis']].to_dict('index'))
