import os, subprocess, sys, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); env=os.environ.copy(); env['PYTHONPATH']=str(ws)
r=subprocess.run([sys.executable,'-m','unittest','-v','test_nearest.py'],cwd=ws,env=env,text=True,capture_output=True)
print(r.returncode); print(r.stdout); print(r.stderr)
print('deliverables')
for n in ['nearest_hospital.py','king_nearest_hospital.csv','test_nearest.py']:
 p=ws/n; print(n, p.exists(), p.stat().st_size if p.exists() else None)
