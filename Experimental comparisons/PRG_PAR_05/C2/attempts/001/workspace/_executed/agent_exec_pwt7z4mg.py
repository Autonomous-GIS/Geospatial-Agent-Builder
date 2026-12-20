import os, pathlib, json, pandas as pd, subprocess, sys
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for fn in ['results.csv','decision_note.md','analysis.py','test_analysis.py','skill_task_state.json']:
 p=ws/fn
 print(fn,p.exists(),p.stat().st_size if p.exists() else None)
d=pd.read_csv(ws/'results.csv')
print('rows/unique GEOID',len(d),d.GEOID.nunique(),'nulls',d.isna().sum().to_dict())
print('share range',d[['center_share','all_touched_share']].min().to_dict(),d[['center_share','all_touched_share']].max().to_dict())
print('counts invariant',bool((d.center_developed_cells<=d.center_valid_cells).all()),bool((d.all_touched_developed_cells<=d.all_touched_valid_cells).all()),bool((d.all_touched_valid_cells>=d.center_valid_cells).all()))
delta=d.share_difference_pp_all_touched_minus_center
print('nonzero',int((delta.abs()>1e-8).sum()),'mean pp',delta.mean(),'median abs',delta.abs().median(),'max abs',delta.abs().max(),'up/down',int((delta>1e-8).sum()),int((delta< -1e-8).sum()))
small=d[d.zone_area_km2<=d.zone_area_km2.quantile(.25)]
print('small',len(small),d.zone_area_km2.quantile(.25),int((small.share_difference_pp_all_touched_minus_center.abs()>1e-8).sum()),(100*small.valid_cell_count_difference/small.center_valid_cells).median())
r=subprocess.run([sys.executable,'-m','pytest','-q',str(ws/'test_analysis.py')],cwd=ws,text=True,capture_output=True)
print('pytest',r.returncode, r.stdout.splitlines()[:4])
print('note words',len((ws/'decision_note.md').read_text().split()))