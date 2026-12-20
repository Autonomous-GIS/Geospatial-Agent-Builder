import os, subprocess,sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('transform_geom(counties.crs, src.crs, mapping(county_geom))','transform_geom(CRS, src.crs, mapping(county_geom))').replace('extent = (bounds[1], bounds[3], bounds[0], bounds[2])','extent = (bounds[0], bounds[2], bounds[1], bounds[3])')
open(p,'w').write(s)
r=subprocess.run([sys.executable,p],capture_output=True,text=True,timeout=240)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[-2500:])