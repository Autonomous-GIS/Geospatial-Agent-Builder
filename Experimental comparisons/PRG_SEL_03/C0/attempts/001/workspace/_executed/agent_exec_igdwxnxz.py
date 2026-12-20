import os, subprocess
w=os.environ['AGENT_WORKSPACE']; inp=os.environ['AGENT_DATA_DIR']
r=subprocess.run(['python',os.path.join(w,'analysis.py'),'--roads',os.path.join(inp,'roads_pa.gpkg'),'--counties',os.path.join(inp,'counties.geojson'),'--output',os.path.join(w,'results.csv')],capture_output=True,text=True,timeout=240)
print(r.returncode,r.stdout,r.stderr[:1500])