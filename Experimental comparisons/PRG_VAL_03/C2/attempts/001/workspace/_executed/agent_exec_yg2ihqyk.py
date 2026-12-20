import geopandas as gpd, pandas as pd, pathlib, os, numpy as np
from pyproj import CRS
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(D/'hospitals.csv'); c=gpd.read_file(D/'counties.geojson'); p=c[c.GEOID.astype(str).str.zfill(5)=='04019'].copy()
crs=CRS.from_epsg(32612)
pp=p.to_crs(crs); hp=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326').to_crs(crs)
print('county area km2',pp.geometry.area.sum()/1e6,'source Census sqmi conversion', float(p.CENSUSAREA.iloc[0])*2.589988110336)
print('valid county',p.geometry.is_valid.tolist(), 'area geographic',p.geometry.area.sum())
openh=h[h.status.astype(str).str.strip().str.upper()=='OPEN']
# approximate candidates geoms within 10 km to edge incl? distance
op=hp.loc[openh.index]
dists=op.geometry.distance(pp.geometry.iloc[0])
near=openh.loc[dists[dists<=10000].index]
print('open total',len(openh),'candidate open <=10k county',len(near))
print(near[['hospital_id','name','state','county','latitude','longitude']].to_string(index=False))
print('closed near',h[(h.status=='CLOSED') & (h.index.isin(hp.index[hp.geometry.distance(pp.geometry.iloc[0])<=10000]))][['hospital_id','name','state','county']].to_string(index=False))
print('AZ facilities all',h.state.value_counts().to_dict(),'AZ county values',h[h.state=='AZ'].county.value_counts().to_dict())
print('ID duplicates',h.hospital_id.duplicated().sum(),'coord invalid',(~h.latitude.between(-90,90)|~h.longitude.between(-180,180)).sum())
