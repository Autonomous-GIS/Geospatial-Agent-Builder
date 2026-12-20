import pandas as pd, numpy as np
# exact intersects
countygeom=county.geometry.iloc[0]
sel=roads[roads.geometry.intersects(countygeom)].copy()
print('selected',len(sel),'unique IDs',sel.LINEARID.nunique(),'null',sel.LINEARID.isna().sum(),'blank',sel.LINEARID.fillna('').str.strip().eq('').sum())
counts=sel.groupby('LINEARID',dropna=False).size()
print('id groups',len(counts),'repeat IDs',int((counts>1).sum()),'excess records',int((counts-1).clip(lower=0).sum()),'max',counts.max())
rep=sel[sel.LINEARID.isin(counts[counts>1].index)].copy()
print('repeated rows',len(rep),'unique fullname counts',rep.groupby('LINEARID').FULLNAME.nunique().value_counts().sort_index().to_dict())
print('attributes counts group signatures',rep.groupby('LINEARID')[['FULLNAME','RTTYP','MTFCC','state_code','county_geoid']].nunique().max())
print('distinct geom group counts',rep.groupby('LINEARID').geometry.apply(lambda x:x.to_wkb().nunique()).describe().to_string())
# groups w attribute conflict
attr=['FULLNAME','RTTYP','MTFCC','state_code','county_geoid']
num=rep.groupby('LINEARID')[attr].nunique(dropna=False)
conf=num.gt(1).any(axis=1)
print('ids attrs conflict',conf.sum(), 'by field', num.gt(1).sum().to_dict())
print('id multiplicity distribution',counts.value_counts().sort_index().to_dict())