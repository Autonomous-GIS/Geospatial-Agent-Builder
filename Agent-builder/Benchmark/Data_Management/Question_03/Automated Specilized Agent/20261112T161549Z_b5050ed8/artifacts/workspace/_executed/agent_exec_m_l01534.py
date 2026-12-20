import os,sys,subprocess,pyproj
env=os.environ.copy();env['PROJ_LIB']=pyproj.datadir.get_data_dir()
code="import geopandas as gpd; g=gpd.read_file(r'%s',layer='nta_brooklyn'); print(len(g),g.crs)" % (os.path.join(os.environ['AGENT_DATA_DIR'],'nta_brooklyn.gpkg'))
p=subprocess.run([sys.executable,'-c',code],env=env,capture_output=True,text=True)
print('rc',p.returncode,'stdout',p.stdout,'stderr',p.stderr[-1000:])