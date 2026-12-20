import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,'compare_developed_area.py'],cwd=w,text=True,capture_output=True,timeout=300)
print(r.returncode,r.stdout[-1000:],r.stderr[-2500:])