import os,subprocess,sys,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,'-m','pytest','-q',str(w/'test_pa_tract_acs.py')],cwd=w,text=True,capture_output=True,env=os.environ.copy())
report=json.loads((w/'pa_data_test_report.json').read_text())
print(p.stdout.strip()); print('report JSON valid:',report['test_summary']);
for f in ['test_pa_tract_acs.py','pa_data_test_report.json','validation_notes.md']:
 print(f,(w/f).exists(),(w/f).stat().st_size)
