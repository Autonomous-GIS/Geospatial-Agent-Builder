import os,subprocess,hashlib
w=os.environ['AGENT_WORKSPACE'];inp=os.environ['AGENT_DATA_DIR']; out=os.path.join(w,'results.csv')
res=subprocess.run(['python',os.path.join(w,'analysis.py'),'--roads',os.path.join(inp,'roads_pa.gpkg'),'--counties',os.path.join(inp,'counties.geojson'),'--output',out],capture_output=True,text=True,timeout=240)
print(res.returncode,res.stdout,res.stderr[:500])
print('size',os.path.getsize(out),'sha256',hashlib.sha256(open(out,'rb').read()).hexdigest())