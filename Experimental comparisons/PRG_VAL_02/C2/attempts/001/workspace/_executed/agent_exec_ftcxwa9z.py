import os,pathlib,subprocess,sys,csv
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
t=subprocess.run([sys.executable,'-m','pytest','-q','test_developed_area.py'],cwd=ws,text=True,capture_output=True)
print('pytest exit',t.returncode,t.stdout,t.stderr)
p=subprocess.run([sys.executable,str(ws/'compare_developed_area.py')],cwd=ws,text=True,capture_output=True,timeout=240)
print('script exit',p.returncode,p.stdout,p.stderr)
with open(ws/'miami_developed_area_checks.csv',newline='') as f:
 rows=list(csv.DictReader(f))
print('csv rows',len(rows))
for r in rows[:5]: print(r['check'],r['value'],r['units'],r['status'])
