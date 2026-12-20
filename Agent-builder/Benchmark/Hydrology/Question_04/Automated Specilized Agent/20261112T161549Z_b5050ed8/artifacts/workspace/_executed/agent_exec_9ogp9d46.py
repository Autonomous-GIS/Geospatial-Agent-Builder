import os, subprocess, pathlib, pyproj, geopandas as gpd
ws=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']; db=ws+'/grassdb'; loc=db+'/lancaster'
os.makedirs(db,exist_ok=True)
# Create persistent location
r=subprocess.run(['grass','-c','EPSG:26918',loc,'-e'],capture_output=True,text=True)
print('create',r.returncode,(r.stdout+r.stderr)[-1500:])
p=gpd.read_file(data+'/conestoga_outlet.gpkg').geometry.iloc[0]
xy=pyproj.Transformer.from_crs(4326,26918,always_xy=True).transform(p.x,p.y)
script=ws+'/delineate.sh'
open(script,'w').write(f'''#!/bin/bash
set -e
r.in.gdal input="{data}/H01_lancaster_dem.tif" output=dem --overwrite
 g.region raster=dem
r.watershed -s elevation=dem accumulation=acc drainage=drain --overwrite memory=1200
r.water.outlet input=drain output=basin coordinates={xy[0]},{xy[1]} --overwrite
r.out.gdal input=basin output="{ws}/dem_basin.tif" format=GTiff createopt="COMPRESS=LZW" --overwrite
r.out.gdal input=acc output="{ws}/dem_accumulation.tif" format=GTiff createopt="COMPRESS=LZW" --overwrite
''')
os.chmod(script,0o755)
cmd=['grass',loc+'/PERMANENT','--exec',script]
r=subprocess.run(cmd,capture_output=True,text=True,timeout=1000)
print('run',r.returncode,'stdout tail',r.stdout[-3000:],'stderr tail',r.stderr[-3000:])
print('exists',[(f,os.path.exists(ws+'/'+f)) for f in ['dem_basin.tif','dem_accumulation.tif']])
print('outlet UTM',xy)