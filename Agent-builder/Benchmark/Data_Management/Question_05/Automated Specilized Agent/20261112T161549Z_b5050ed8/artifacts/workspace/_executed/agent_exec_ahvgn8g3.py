import os
from pathlib import Path
import pandas as pd
from shapely.geometry import Point,shape
import fiona
D=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(D/'facilities_brooklyn.csv',dtype={'nta2020':str})
with fiona.open(D/'nta_brooklyn.gpkg') as src: pl=[(dict(f['properties'])['nta2020'],shape(f['geometry'])) for f in src]
calc=[]
for r in df.itertuples():
 if r.latitude==0 or r.longitude==0: calc.append(None);continue
 hits=[n for n,g in pl if g.covers(Point(r.longitude,r.latitude))]; calc.append(hits[0] if hits else None)
calc=pd.Series(calc); valid=df.nta2020.notna()&df.latitude.ne(0); bad=valid&df.nta2020.ne(calc)
out=df.loc[bad,['facname','latitude','longitude','nta2020','datasource','servarea']].copy(); out['point_assignment']=calc[bad].values
print('mismatch count',bad.sum()); print(out.to_string(index=False))
print('all recorded NTA code frequencies outside geometry set')
print(df.loc[df.nta2020.isin(['MN0303','MN0101','MN0191','QN1003']),['facname','nta2020','latitude','longitude','datasource']].to_string(index=False))
# CSV x/y coords examples and whether equal WKT xy
print('xy sample', df[['latitude','longitude','xcoord','ycoord','geometry']].head(5).to_dict('records'))
