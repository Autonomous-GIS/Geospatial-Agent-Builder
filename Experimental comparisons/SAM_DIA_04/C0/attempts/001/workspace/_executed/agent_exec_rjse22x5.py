import os,subprocess,sys
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
s=open(p).read().replace('Developed land was defined as codes 21–24 (standard NLCD developed classes).', 'Assuming conventional NLCD class coding, developed land was defined as codes 21–24 (standard developed classes); the raster itself has no descriptive metadata to independently confirm the product/class legend.')
open(p,'w').write(s)
r=subprocess.run([sys.executable,p],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr)
print('note words',len(open(os.environ['AGENT_WORKSPACE']+'/decision_note.md').read().split()))