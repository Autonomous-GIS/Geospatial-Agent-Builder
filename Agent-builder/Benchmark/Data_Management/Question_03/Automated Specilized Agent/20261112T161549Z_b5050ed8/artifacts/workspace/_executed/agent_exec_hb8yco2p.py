import os,pandas as pd,numpy as np, re
from pathlib import Path
from shapely import wkt
D=Path(os.environ['AGENT_DATA_DIR']); f=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False)
# Numeric coordinate and geometry agreement
x=pd.to_numeric(f.xcoord.astype(str).str.replace(',','',regex=False),errors='coerce')
y=pd.to_numeric(f.ycoord.astype(str).str.replace(',','',regex=False),errors='coerce')
valid=f.geometry.notna()
coords=np.array([wkt.loads(s).coords[0] for s in f.loc[valid,'geometry']])
print('WKT vs x/y max abs:',np.max(np.abs(coords[:,0]-x[valid].to_numpy())),np.max(np.abs(coords[:,1]-y[valid].to_numpy())))
print('WKT counts',f.geometry.str.extract(r'^([A-Z]+)\(')[0].value_counts(dropna=False).to_dict())
print('0 coordinate counts',((x==0)&(y==0)).sum(),'geometry null',(~valid).sum(),'partial coord zeros',(((x==0)^(y==0))).sum())
print('numeric distinct / unusual')
for c in ['capacity','addressnum','zipcode','bin','bbl','ct2010','ct2020','nta2010','nta2020','schooldist','policeprct']:
 print(c,'null',f[c].isna().sum(),'unique',f[c].nunique(dropna=True),'zero',int((f[c].astype(str).str.replace(',','',regex=False)=='0').sum()))
print('duplicate xy non-null',f.loc[valid].assign(xx=x[valid],yy=y[valid]).duplicated(['xx','yy']).sum())
print('geometry column values nonpoint counts',f.loc[valid,'geometry'].str.contains('POINT',case=False,na=False).all())
print('strange ranges lat lon',f.latitude.min(),f.latitude.max(),f.longitude.min(),f.longitude.max())
print('source field missing top',f.isna().sum().sort_values(ascending=False).head(15).to_dict())