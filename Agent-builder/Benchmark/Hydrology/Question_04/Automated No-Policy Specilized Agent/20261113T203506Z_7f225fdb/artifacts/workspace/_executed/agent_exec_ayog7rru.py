import os,subprocess
D=os.environ['AGENT_DATA_DIR'];dem=os.path.join(D,'H01_lancaster_dem.tif');
for name,x,y in [('alt',390979.09406340466,4433997.426908621),('near',391009.0950633261,4434107.430574999)]:
 script=f"r.in.gdal input='{dem}' output=dem --overwrite && g.region raster=dem && r.watershed -s -a elevation=dem accumulation=acc drainage=drainage memory=4000 --overwrite && r.water.outlet input=drainage output=basin coordinates={x},{y} --overwrite && r.univar -g map=basin"
 r=subprocess.run(['grass','--tmp-location','EPSG:26918','--exec','bash','-lc',script],capture_output=True,text=True,timeout=600)
 print(name,'rc',r.returncode,'stats',r.stdout[r.stdout.find('n='):r.stdout.find('null_cells=')].strip(),'err',r.stderr[-100:])