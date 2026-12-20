import os,json,pandas as pd,numpy as np
from shapely.geometry import shape,Point
w=os.environ['AGENT_WORKSPACE']; b=os.environ['AGENT_DATA_DIR']
raw=pd.read_csv(os.path.join(b,'hospitals.csv')); x=raw[(raw.state=='TX')&(raw.county_fips==48201)&(raw.status=='OPEN')]
gj=json.load(open(os.path.join(b,'counties.geojson'))); poly=shape(next(f['geometry'] for f in gj['features'] if f['properties']['GEOID']=='48201'))
inside=[poly.covers(Point(lon,lat)) for lon,lat in zip(x.longitude,x.latitude)]
out=pd.read_csv(os.path.join(w,'map_data.csv'))
print('open',len(x),'inside county',sum(inside),'unique IDs',x.hospital_id.nunique(),'output rows',len(out),'exact group n max',out.exact_coordinate_group_n.max(),'multi groups',out.nearby_group_id.nunique(),'multi records',out.nearby_group_id.notna().sum())
print('csv required cols',out.columns.tolist()[-6:]); print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['map.png','map_data.csv','analysis.py']])