from pathlib import Path
import os,re,json,geopandas as gpd
W=Path(os.environ['AGENT_WORKSPACE']);p=W/'index.html';s=p.read_text();s=s.replace("app.selectedNta=code;$('nta').value=code;app.selected=null;updateStats();", "app.selectedNta=code;$('nta').value=code;app.selected=null;$('details').textContent='Select a feature on the map or in the records list to inspect its supplied attributes.';updateStats();")
p.write_text(s)
# count coordinates recursively across list/tuple
report=json.loads((W/'evaluation_report.json').read_text())
def cc(x):
 if isinstance(x,(list,tuple)):
  if len(x)>=2 and isinstance(x[0],(int,float)) and isinstance(x[1],(int,float)):return 1
  return sum(cc(y) for y in x)
 return 0
for k,f in [('parks','parks.geojson'),('schools','schools.geojson'),('neighborhoods','neighborhoods.geojson')]:
 fc=json.loads((W/f).read_text());report['coordinate_counts'][k]=sum(cc(feat['geometry']['coordinates']) for feat in fc['features'])
report['coordinate_counts_note']='Number of coordinate positions (vertices for polygons; one position per school point); exact unsimplified source geometry vertices.'
(W/'evaluation_report.json').write_text(json.dumps(report,indent=2))
print(report['coordinate_counts'])