import os,subprocess,sys,csv
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,'-m','unittest','-v','test_developed_area.py'],cwd=w,text=True,capture_output=True)
print('tests:',r.returncode,r.stderr[-1000:])
with open(w+'/miami_developed_area_checks.csv') as f:
 rows=list(csv.DictReader(f))
print('CSV rows',len(rows))
for x in rows[:9]:print(x)
