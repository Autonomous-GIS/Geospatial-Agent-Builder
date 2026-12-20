import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE'];
r=subprocess.run([sys.executable,'-m','pytest','-q',os.path.join(w,'test_pa_tract_acs.py'),'--junitxml='+os.path.join(w,'pytest-results.xml')],cwd=w,text=True,capture_output=True,env=os.environ.copy())
print('exit',r.returncode);print(r.stdout);print(r.stderr[-2500:])