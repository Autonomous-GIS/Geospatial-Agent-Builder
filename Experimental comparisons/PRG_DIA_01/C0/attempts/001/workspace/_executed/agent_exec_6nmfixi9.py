import os,subprocess
p=os.path.join(os.environ['AGENT_WORKSPACE'],'tiled_roads.py')
s=open(p).read().replace('valid.nsmallest(n, "_key").drop(columns="_key")','valid.sort_values("_key").head(n).drop(columns="_key")')
open(p,'w').write(s)
r=subprocess.run(['python',p],capture_output=True,text=True,timeout=300)
print('exit',r.returncode);print(r.stdout);print(r.stderr[-3000:])