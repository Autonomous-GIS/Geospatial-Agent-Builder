import os, subprocess, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
env=os.environ.copy(); env['PYTHONPATH']=str(ws)+os.pathsep+env.get('PYTHONPATH','')
p=subprocess.run(['pytest','-q','-ra',str(ws/'test_pa_tract_acs.py')],cwd=ws,env=env,text=True,capture_output=True)
print('exit',p.returncode); print(p.stdout); print(p.stderr[-5000:])