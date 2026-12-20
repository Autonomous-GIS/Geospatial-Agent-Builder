import os,subprocess,pyproj,json,time
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; dem=os.path.join(D,'H01_lancaster_dem.tif'); loc=os.path.join(W,'grass_loc');
# use temporary GRASS location via EPSG and run import/flow; preserve outputs in Workspace
cmd=['grass','--tmp-location','EPSG:26918','--exec','bash','-lc',f"r.in.gdal input='{dem}' output=dem --overwrite && g.region raster=dem && r.watershed elevation=dem accumulation=acc drainage=drainage memory=4000 --overwrite && r.out.gdal input=acc output='{W}/dem_accum.tif' format=GTiff createopt='COMPRESS=LZW' --overwrite && r.out.gdal input=drainage output='{W}/dem_drainage.tif' format=GTiff createopt='COMPRESS=LZW' --overwrite"]
r=subprocess.run(cmd,capture_output=True,text=True,timeout=600)
print('return',r.returncode,'stdout tail',r.stdout[-3000:],'stderr tail',r.stderr[-2000:])