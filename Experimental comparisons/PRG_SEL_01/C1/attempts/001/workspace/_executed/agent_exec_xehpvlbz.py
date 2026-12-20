import os,subprocess,sys
ws=os.environ['AGENT_WORKSPACE']; inp=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg')
r=subprocess.run([sys.executable,os.path.join(ws,'aggregate_roads.py'),'--input',inp,'--output-dir',ws],text=True,capture_output=True)
print('exit',r.returncode); print(r.stdout); print(r.stderr[-4000:])