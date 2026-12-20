import os,subprocess,pathlib,json,pandas as pd
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(ws/'tiled_roads.py')],capture_output=True,text=True,timeout=1200)
print('exit',r.returncode,'stderr',r.stderr[-2000:]);
if r.returncode==0:
 d=json.loads(r.stdout); print(json.dumps(d['summary'],indent=2));
 print('csv',pd.read_csv(ws/'tiling_comparison.csv').shape)
 print((ws/'diagnostics.md').read_text()[:5000])
else: print(r.stdout[-2000:])