import os,subprocess,pandas as pd
p=os.path.join(os.environ['AGENT_WORKSPACE'],'tiled_roads.py')
s=open(p).read().replace('float_format="%.9f"','float_format="%.12f"')
open(p,'w').write(s)
r=subprocess.run(['python',p],capture_output=True,text=True,timeout=300)
print('exit',r.returncode,r.stdout.strip(),r.stderr[-500:])
print(open(os.path.join(os.environ['AGENT_WORKSPACE'],'tiling_comparison.csv')).read())
