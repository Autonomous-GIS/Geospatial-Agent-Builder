import os,pathlib,subprocess,sys,json,csv
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for cmd in [[sys.executable,'-m','pytest','-q','test_developed_area.py'],[sys.executable,str(ws/'compare_developed_area.py')]]:
 p=subprocess.run(cmd,cwd=ws,text=True,capture_output=True,timeout=240)
 print('CMD',cmd[1:],'exit',p.returncode,'\n',p.stdout,'\nERR',p.stderr)
 if p.returncode: raise SystemExit(p.returncode)
with open(ws/'miami_developed_area_checks.csv',newline='') as f: rows=list(csv.DictReader(f))
print('CSV checks',[(r['check'],r['value']) for r in rows[:5]])
