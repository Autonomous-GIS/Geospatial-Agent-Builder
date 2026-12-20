import geopandas as gpd, pandas as pd, numpy as np, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(base/'tracts_az.gpkg')
h=pd.read_csv(base/'hospitals.csv')
pinal=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].copy()
print('pinal tracts',len(pinal),'tract codes',pinal.GEOID.nunique(),'GEOID range',pinal.GEOID.min(),pinal.GEOID.max())
print('geom valid',pinal.geometry.is_valid.sum(),'/',len(pinal),'null',pinal.geometry.isna().sum())
print('hospital states',h.state.value_counts(dropna=False).to_dict())
print('county fips distinct',h.county_fips.nunique(),'AZ status',h.status.value_counts().to_dict())
openaz=h[(h.state=='AZ')&(h.status=='OPEN')].copy()
print('open AZ',len(openaz),'unique ids',openaz.hospital_id.nunique(),'null loc',openaz[['latitude','longitude']].isna().any(axis=1).sum())
print('coords range',openaz.latitude.min(),openaz.latitude.max(),openaz.longitude.min(),openaz.longitude.max())
print('open type',openaz.type.value_counts(dropna=False).to_dict())
print('tract centroid/intpt cross-check')
from shapely.geometry import Point
pts=[Point(x,y) for x,y in zip(pinal.INTPTLON.astype(float),pinal.INTPTLAT.astype(float))]
print('intpt inside',sum(poly.covers(pt) for poly,pt in zip(pinal.geometry,pts)),'of',len(pts))
print('hospital duplicate IDs',h.hospital_id.duplicated().sum(),'duplicate exact coordinates open',openaz.duplicated(['latitude','longitude']).sum())
