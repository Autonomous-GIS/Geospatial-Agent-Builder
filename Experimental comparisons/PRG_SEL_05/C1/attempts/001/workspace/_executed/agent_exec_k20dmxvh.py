import os, sys, subprocess
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
t=subprocess.run([sys.executable,'-m','pytest','-q',os.path.join(W,'test_analysis.py')],cwd=W,capture_output=True,text=True,timeout=120)
print(t.returncode,t.stdout,t.stderr[:2000])
p=subprocess.run([sys.executable,os.path.join(W,'analysis.py'),'--tracts',os.path.join(D,'tracts_wa.gpkg'),'--roads',os.path.join(D,'roads_wa.gpkg'),'--output',os.path.join(W,'results.csv')],capture_output=True,text=True,timeout=300)
print('analysis',p.returncode,p.stdout,p.stderr[:2000])