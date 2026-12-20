import os, pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE']+'/analysis.py'); s=p.read_text()
s=s.replace('county_xy = shape({"type": county_geom.geom_type,\n                    "coordinates": county_geom.__geo_interface__["coordinates"]})\n# Transform via shapely\'s coordinate operation.\nfrom shapely.ops import transform as geom_transform\ncounty_xy = geom_transform(lambda x, y, z=None: project.transform(x, y), county_geom)', 'from shapely.ops import transform as geom_transform\ncounty_xy = geom_transform(lambda x, y, z=None: project.transform(x, y), county_geom)')
s=s.replace('zoom=(min(x)-8500, min(y)-5500, max(x)+6500, max(y)+6500)\n# Restrict to central cluster extent; overview still shows every site.\nzx0,zx1=-113500,-78000\nzy0,zy1=3500000,3618000', '# Detail square in UTM 12N; two outlying southern/western sites stay on overview.\nzx0,zx1=480000,530000\nzy0,zy1=3550000,3600000')
s=s.replace('The one site outside the detail remains visible in the overview.', 'The two southern/western sites outside the detail remain visible in the overview.')
s=s.replace('The southwest site is shown only in the county overview.', 'Two southern/western sites are shown only in the county overview.')
p.write_text(s)
import subprocess
r=subprocess.run(['python',str(p)],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr[-500:])