import os, subprocess, sys
b=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
p=subprocess.run([sys.executable,os.path.join(w,'terrain_cover_pipeline.py'),'--elevation',os.path.join(b,'elevation_tx.tif'),'--landcover',os.path.join(b,'landcover_tx.tif'),'--counties',os.path.join(b,'counties.geojson'),'--csv',os.path.join(w,'travis_terrain_cover.csv'),'--metadata',os.path.join(w,'grid_metadata.json')],capture_output=True,text=True,timeout=240)
print(p.returncode,p.stdout,p.stderr[:3000])