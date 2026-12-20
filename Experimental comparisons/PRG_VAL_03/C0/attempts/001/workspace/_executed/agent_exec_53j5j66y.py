import sys,os
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
import analysis
from shapely.geometry import shape,Point
from shapely.ops import transform
from pyproj import Transformer
county, hs=analysis.load_inputs(os.environ['AGENT_DATA_DIR'])
t=Transformer.from_crs(4326,26912,always_xy=True).transform
cg=transform(t,shape(county))
from collections import Counter
counts=Counter()
for h in hs:
 if h['status'].strip().upper()!='OPEN': continue
 try: p=Point(t(float(h['longitude']),float(h['latitude'])))
 except:continue
 d=p.distance(cg)/1000
 if d<=10: counts['within10']+=1; counts['local county' if h.get('county_fips')=='04019' else 'external']+=1
 if d<=5: counts['within5']+=1; counts['external5' if h.get('county_fips')!='04019' else 'county5']+=1
print(counts)
