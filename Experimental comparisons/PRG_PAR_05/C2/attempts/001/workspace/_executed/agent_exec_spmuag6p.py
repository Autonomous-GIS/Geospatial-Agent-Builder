import os,subprocess,sys,pandas as pd,numpy as np
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); env=os.environ.copy()
r=subprocess.run([sys.executable,str(ws/'analysis.py')],cwd=ws,env=env,text=True,capture_output=True)
t=subprocess.run([sys.executable,'-m','pytest','-q',str(ws/'test_analysis.py')],cwd=ws,env=env,text=True,capture_output=True)
print('ANALYSIS',r.returncode,r.stdout,r.stderr[:500]); print('TESTS',t.returncode,t.stdout[:200],t.stderr[:500])
d=pd.read_csv(ws/'results.csv'); delta=d.share_difference_pp_all_touched_minus_center
print('n',len(d),'center mean/med',d.center_share.mean(),d.center_share.median(),'touch mean/med',d.all_touched_share.mean(),d.all_touched_share.median())
print('delta changed',int((delta.abs()>1e-8).sum()),'up/down',int((delta>1e-8).sum()),int((delta< -1e-8).sum()),'mean',delta.mean(),'median abs',delta.abs().median(),'maxabs',delta.abs().max())
q=d.zone_area_km2.quantile(.25); small=d[d.zone_area_km2<=q]
print('small q',len(small),q,'nchanged',int((small.share_difference_pp_all_touched_minus_center.abs()>1e-8).sum()),'median count increase %',np.median(100*small.valid_cell_count_difference/small.center_valid_cells),'mean abs delta',small.share_difference_pp_all_touched_minus_center.abs().mean())
print('min center cells',d.center_valid_cells.min(),'median',d.center_valid_cells.median(),'max all-touch growth',d.valid_cell_count_difference.max())