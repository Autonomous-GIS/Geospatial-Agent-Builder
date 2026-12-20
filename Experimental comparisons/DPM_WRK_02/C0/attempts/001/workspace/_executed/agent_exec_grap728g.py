import os, subprocess,sys,fiona
ws=os.environ['AGENT_WORKSPACE']; p=os.path.join(ws,'build_maricopa_roads_by_tract.py')
r=subprocess.run([sys.executable,p],capture_output=True,text=True,timeout=600)
print('run',r.returncode,r.stdout.strip(),r.stderr[-500:])
gp=os.path.join(ws,'maricopa_roads_by_tract.gpkg')
print('layers',fiona.listlayers(gp),[(l,len(fiona.open(gp,layer=l))) for l in fiona.listlayers(gp)])