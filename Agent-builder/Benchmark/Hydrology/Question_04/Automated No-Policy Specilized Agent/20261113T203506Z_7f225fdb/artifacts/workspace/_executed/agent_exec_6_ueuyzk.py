import os,subprocess
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE'];dem=os.path.join(D,'H01_lancaster_dem.tif'); x,y=391009.0950633261,4434117.4309083065
script=f"r.in.gdal input='{dem}' output=dem --overwrite && g.region raster=dem && r.watershed -s -a elevation=dem accumulation=acc drainage=drainage memory=4000 --overwrite && r.water.outlet input=drainage output=basin coordinates={x},{y} --overwrite && r.univar -g map=basin && r.out.gdal input=basin output='{W}/dem_basin_screen.tif' format=GTiff createopt='COMPRESS=LZW' --overwrite"
r=subprocess.run(['grass','--tmp-location','EPSG:26918','--exec','bash','-lc',script],capture_output=True,text=True,timeout=600)
print('return',r.returncode,'stdout',r.stdout[-1000:],'stderr',r.stderr[-1200:])