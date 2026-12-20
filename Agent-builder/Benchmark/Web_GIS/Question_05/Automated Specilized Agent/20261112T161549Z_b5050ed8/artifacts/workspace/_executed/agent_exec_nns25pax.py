from pathlib import Path
import os,json
W=Path(os.environ['AGENT_WORKSPACE']);rp=W/'evaluation_report.json';report=json.loads(rp.read_text())
def cc(x):
 if isinstance(x,(list,tuple)):
  if len(x)>=2 and isinstance(x[0],(int,float)) and isinstance(x[1],(int,float)):return 1
  return sum(cc(y) for y in x)
 return 0
coords={}
for k,f in [('parks','parks.geojson'),('schools','schools.geojson'),('neighborhoods','neighborhoods.geojson')]:
 fc=json.loads((W/f).read_text());coords[k]=sum(cc(z['geometry']['coordinates']) for z in fc['features'])
report['integrity_checks']['coordinate_counts']=coords
report['integrity_checks']['coordinate_counts_note']='Number of coordinate positions (vertices for polygons; one position per school point); exact unsimplified source geometry vertices.'
rp.write_text(json.dumps(report,indent=2));print(coords)