import os,pathlib,subprocess,sys
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); data=pathlib.Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run([sys.executable,'-m','pytest','-q',str(ws/'test_terrain_cover_pipeline.py')],cwd=ws,text=True,capture_output=True)
print('TEST',r.returncode,r.stdout,r.stderr)
r2=subprocess.run([sys.executable,str(ws/'terrain_cover_pipeline.py'),'--elevation',str(data/'elevation_tx.tif'),'--landcover',str(data/'landcover_tx.tif'),'--counties',str(data/'counties.geojson'),'--csv',str(ws/'travis_terrain_cover.csv'),'--metadata',str(ws/'grid_metadata.json')],cwd=ws,text=True,capture_output=True)
print('RUN',r2.returncode,r2.stdout,r2.stderr[-2000:])