import os, subprocess, sys
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,'-m','unittest','-v','test_poverty_pipeline.py'],cwd=W,text=True,capture_output=True); print(r.stdout); print(r.stderr); print('tests exit',r.returncode)
r2=subprocess.run([sys.executable,os.path.join(W,'poverty_pipeline.py'),'--data-dir',D,'--output-dir',W],cwd=W,text=True,capture_output=True); print(r2.stdout); print(r2.stderr); print('build exit',r2.returncode)