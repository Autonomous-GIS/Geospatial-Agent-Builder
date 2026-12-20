import os,json,pandas as pd,numpy as np
from pyproj import Transformer,CRS
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
raw=pd.read_csv(d/'hospitals.csv'); expected=raw[(raw.state=='TX')&(raw.county_fips==48201)&(raw.status.astype(str).str.upper()=='OPEN')].copy()
out=pd.read_csv(w/'map_data.csv')
print('exists/sizes', {f:(w/f).exists() and (w/f).stat().st_size for f in ['map.png','map_data.csv','decision_note.md','analysis.py']})
print('counts expected/output',len(expected),len(out),'same ids',set(expected.hospital_id)==set(out.hospital_id),'same coords',np.allclose(expected[['longitude','latitude']].sort_values('longitude').to_numpy(),out[['longitude','latitude']].sort_values('longitude').to_numpy()))
print('status only',out.status.value_counts(dropna=False).to_dict(),'source name values',out.name.value_counts(dropna=False).head(5).to_dict())
print('source pair groups',expected.groupby(['longitude','latitude']).size().value_counts().to_dict(),'CSV exact groups',out.exact_coordinate_group_n.value_counts().to_dict())
print('near groups',out[out.nearby_group_id.ne('')].groupby('nearby_group_id').hospital_id.agg(list).to_dict())
crs=CRS.from_epsg(26915); print('CRS',crs.name,crs.axis_info[0].unit_name,crs.area_of_use.name)
fwd=Transformer.from_crs(4326,26915,always_xy=True); rev=Transformer.from_crs(26915,4326,always_xy=True)
x,y=fwd.transform(expected.longitude.to_numpy(),expected.latitude.to_numpy()); lon2,lat2=rev.transform(x,y)
print('round trip max deg',max(np.max(abs(lon2-expected.longitude)),np.max(abs(lat2-expected.latitude))))
note=(w/'decision_note.md').read_text(); print('note words',len(note.split()))
from PIL import Image
im=Image.open(w/'map.png'); print('image',im.size,im.mode)
