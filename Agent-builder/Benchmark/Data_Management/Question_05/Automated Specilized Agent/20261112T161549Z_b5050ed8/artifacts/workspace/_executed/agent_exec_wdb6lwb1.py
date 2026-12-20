import os
from pathlib import Path
import pandas as pd
from shapely import wkt
from shapely.geometry import Point, shape
import fiona
D=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(D/'facilities_brooklyn.csv',dtype={'uid':str,'nta2020':str,'geometry':str},low_memory=False)
with fiona.open(D/'nta_brooklyn.gpkg') as src: polys=[(dict(ft['properties']),shape(ft['geometry'])) for ft in src]
calc=[]
for r in df.itertuples():
 if not r.latitude or not r.longitude: calc.append(None);continue
 p=Point(r.longitude,r.latitude); hit=[pr['nta2020'] for pr,g in polys if g.covers(p)]
 calc.append(hit[0] if hit else None)
calc=pd.Series(calc); bad=(df.nta2020.notna()&df.latitude.ne(0)&df.nta2020.ne(calc))
print('OUTSIDE COUNT',int((df.latitude.ne(0)&calc.isna()).sum()))
print('OUTSIDE BY SERVICE AREA',df.loc[df.latitude.ne(0)&calc.isna(),'servarea'].value_counts().to_dict())
print('OUTSIDE BY DOMAIN',df.loc[df.latitude.ne(0)&calc.isna(),'facdomain'].value_counts().to_dict())
print('OUTSIDE samples:')
print(df.loc[df.latitude.ne(0)&calc.isna(),['facname','latitude','longitude','nta2020','datasource','facdomain','servarea']].head(12).to_string(index=False))
print('MISMATCH COUNT',int(bad.sum()),'full mismatch:')
print(df.loc[bad,['facname','latitude','longitude','nta2020','datasource','facdomain','servarea']].to_string(index=False))
# repeat coordinate counts
coord=df[df.latitude.ne(0)].groupby(['latitude','longitude']).size()
print('nonzero rows',int(df.latitude.ne(0).sum()),'unique coordinate pairs',len(coord),'repeated pairs',int((coord>1).sum()),'rows at repeated pairs',int(coord[coord>1].sum()),'maximum repeats',int(coord.max()))
print('same coord/name/source repeated',int(df[df.latitude.ne(0)].duplicated(['latitude','longitude','facname','datasource']).sum()))
# all category/field statistics concise
print('nonzero capacity',int(df.capacity.gt(0).sum()),'0 capacity',int(df.capacity.eq(0).sum()),'typed cap types',df.captype.value_counts(dropna=False).to_dict())
print('n unique names',df.facname.nunique(),'same name repeated records',int(df.facname.duplicated().sum()))
# compare WKT coordinates? lat/lon counts valid coordinate against NTA boundary, NTA coverage stats
print('stored NTA null',int(df.nta2020.isna().sum()),'stored outside codes',df.loc[~df.nta2020.isin([p['nta2020'] for p,g in polys])&df.nta2020.notna(),'nta2020'].value_counts().to_dict())
