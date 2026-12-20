import os,pandas as pd, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for n in ['tiled_roads.py','tiling_comparison.csv','diagnostics.md']:
 p=ws/n; print(n,p.stat().st_size)
d=pd.read_csv(ws/'tiling_comparison.csv'); print('csv rows',len(d),'pass',d.passed.sum(),'cols',d.columns.tolist(),'max abs',d.absolute_difference_m.max()); print((ws/'diagnostics.md').read_text())