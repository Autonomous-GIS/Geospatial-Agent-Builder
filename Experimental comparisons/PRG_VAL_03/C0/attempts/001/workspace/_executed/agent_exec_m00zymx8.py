import os,csv,sys
sys.path.insert(0,os.environ['AGENT_WORKSPACE']); import analysis
from shapely.geometry import shape,Point
from shapely.ops import transform
from pyproj import Transformer
cg,hs=analysis.load_inputs(os.environ['AGENT_DATA_DIR']); t=Transformer.from_crs(4326,26912,always_xy=True).transform; cg=transform(t,shape(cg))
for h in hs:
 if h['status'].strip().upper()!='OPEN': continue
 p=Point(t(float(h['longitude']),float(h['latitude'])))
 if p.distance(cg)<=10000 and not cg.covers(p): print(h['hospital_id'],h['name'],h['county'],h['county_fips'],p.distance(cg))