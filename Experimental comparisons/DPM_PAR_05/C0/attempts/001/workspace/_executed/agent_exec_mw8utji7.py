import pandas as pd,os
from scipy.spatial.distance import cdist
from scipy.spatial import cKDTree
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
x=x[(x.state=='WA')&(x.county_fips==53033)]
o=x[x.status=='OPEN'].copy()
print('all county/open',len(x),len(o),'beds missing',o.beds.isna().sum(),'known sum',o.beds.sum(),'known n',o.beds.notna().sum())
print('type counts',o.type.value_counts().to_dict())
print('duplicates exact:')
print(o.groupby(['latitude','longitude']).filter(lambda g:len(g)>1)[['hospital_id','name','beds','type','latitude','longitude']].to_string(index=False))
# near pairs under 100m haversine
from math import radians,sin,cos,asin,sqrt
R=6371000
rows=list(o.itertuples())
found=[]
for i in range(len(rows)):
 for j in range(i+1,len(rows)):
  a,b=rows[i],rows[j]
  d=2*R*asin(sqrt(sin(radians(a.latitude-b.latitude)/2)**2+cos(radians(a.latitude))*cos(radians(b.latitude))*sin(radians(a.longitude-b.longitude)/2)**2))
  if d<=300: found.append((round(d),a.hospital_id,a.name,a.beds,a.type,b.hospital_id,b.name,b.beds,b.type))
print('pairs <=300m',len(found),found)
print('rows')
print(o[['hospital_id','name','beds','type','latitude','longitude']].to_string(index=False))