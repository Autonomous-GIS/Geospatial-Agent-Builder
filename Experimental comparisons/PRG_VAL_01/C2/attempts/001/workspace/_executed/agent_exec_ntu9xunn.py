import os,pathlib,subprocess,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run(['pytest','-q','-ra','test_pa_tract_acs.py'],cwd=w,text=True,capture_output=True)
print(p.returncode,p.stdout,p.stderr)
