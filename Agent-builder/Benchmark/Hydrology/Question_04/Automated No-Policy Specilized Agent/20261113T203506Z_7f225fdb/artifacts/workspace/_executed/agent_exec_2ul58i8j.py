import subprocess
for cmd in [['grass','--version'],['grass','--help']]:
 r=subprocess.run(cmd,capture_output=True,text=True);print(r.stdout[:1500],r.stderr[:500])