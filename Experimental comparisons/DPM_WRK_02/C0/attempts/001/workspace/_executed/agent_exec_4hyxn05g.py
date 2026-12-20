import os, subprocess,sys,fiona,geopandas as gpd
ws=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,os.path.join(ws,'build_maricopa_roads_by_tract.py')],capture_output=True,text=True,timeout=600)
gp=os.path.join(ws,'maricopa_roads_by_tract.gpkg')
print(r.returncode,r.stdout.strip(),'\n',r.stderr)
print([(l,len(fiona.open(gp,layer=l))) for l in fiona.listlayers(gp)])