import subprocess
for cmd in [['grass','--version'],['grass','--help']]:
 r=subprocess.run(cmd,capture_output=True,text=True); print(cmd,'ret',r.returncode,(r.stdout+r.stderr)[:1000])
