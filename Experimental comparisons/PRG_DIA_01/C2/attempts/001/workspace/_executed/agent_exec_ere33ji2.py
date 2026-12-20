import os,pathlib,subprocess,pandas as pd,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); f=ws/'tiled_roads.py'; s=f.read_text().replace('else "NULL"','else "MISSING"').replace('missing values encoded as `NULL`','missing values encoded as `MISSING`')
f.write_text(s)
r=subprocess.run(['python',str(f)],capture_output=True,text=True,timeout=1200)
print('run',r.returncode,r.stderr[-500:]);
if r.returncode==0:
 d=pd.read_csv(ws/'tiling_comparison.csv'); print('csv',d.shape,'null cells',int(d.isna().sum().sum()),'count mismatches',int((d.count_difference!=0).sum()),'max length diff',float(d.length_difference_m.abs().max()))
 print(json.loads(r.stdout)['summary']['full_length_mismatch_groups_over_1e-6_m'])