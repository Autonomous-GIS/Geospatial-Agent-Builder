import os, pathlib,json,subprocess
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=json.loads((w/'pa_data_test_report.json').read_text())
print('json',r['status'],len(r['checks']),r['execution']['result'])
print('files')
for f in ['test_pa_tract_acs.py','pa_data_test_report.json','validation_notes.md']:
 p=w/f; print(f,p.exists(),p.stat().st_size)
# Final reproducibility rerun
p=subprocess.run(['pytest','-q',str(w/'test_pa_tract_acs.py')],cwd=w,text=True,capture_output=True)
print(p.returncode,p.stdout.strip())