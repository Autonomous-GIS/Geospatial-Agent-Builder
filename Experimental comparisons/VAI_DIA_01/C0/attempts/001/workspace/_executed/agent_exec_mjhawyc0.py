import os, runpy
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
runpy.run_path(p,run_name='__main__')
print('files',[(f,os.path.getsize(os.path.join(os.environ['AGENT_WORKSPACE'],f))) for f in ['coverage_audit.csv','coverage_map.png','decision_note.md','analysis.py']])
