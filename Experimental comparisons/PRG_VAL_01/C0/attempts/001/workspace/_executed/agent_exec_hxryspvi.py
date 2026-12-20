import os, subprocess, sys, json
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'test_pa_tract_acs.py')
r=subprocess.run([sys.executable,p],capture_output=True,text=True)
print('exit',r.returncode);print(r.stdout);print('stderr',r.stderr[:2000]); report=json.load(open(os.path.join(w,'pa_data_test_report.json')));print(json.dumps(report['summary'],indent=2));print(report['tests'])