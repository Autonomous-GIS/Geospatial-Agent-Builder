import os,subprocess,sys,pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode);print(r.stdout);print(r.stderr[:1000]);print('CSV first', (W/'results.csv').read_text().splitlines()[:2])