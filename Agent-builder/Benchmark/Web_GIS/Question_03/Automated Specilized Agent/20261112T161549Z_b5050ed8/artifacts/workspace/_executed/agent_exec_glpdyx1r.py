import os,pathlib,json,zipfile,hashlib,subprocess,sys,time,urllib.request,urllib.error
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); A=W/'brooklyn-webgis'
print('workspace',W)
print('app files:')
for p in sorted(A.rglob('*')):
 if p.is_file(): print(p.relative_to(A),p.stat().st_size)
z=W/'brooklyn-webgis.zip'
print('zip exists',z.exists(),z.stat().st_size if z.exists() else None)
if z.exists():
 with zipfile.ZipFile(z) as f: print('zip integrity',f.testzip(),'members',f.namelist())
print('state exists', (W/'skill_task_state.json').exists())
