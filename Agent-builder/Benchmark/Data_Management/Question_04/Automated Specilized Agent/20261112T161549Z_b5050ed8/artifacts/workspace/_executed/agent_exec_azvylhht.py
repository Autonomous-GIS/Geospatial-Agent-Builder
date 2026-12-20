import os, pathlib, pandas as pd, numpy as np, json
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(base/'facilities_brooklyn.csv',dtype=str,keep_default_na=False)
# frequency counts on key attrs
for c in ['bin','bbl','address','geometry','uid']:
 s=d[c].str.strip()
 vc=s.value_counts(dropna=False)
 print('\n',c,'blank',int(s.eq('').sum()),'literal zero',int(s.isin(['0','0.0','0000000']).sum()), 'distinct nonblank',s[s!=''].nunique(),'values with repeats',int((vc>1).sum()),'rows in repeat groups',int(vc[vc>1].sum()),'largest group',int(vc.max()))
 print('top',vc.head(8).to_dict())
# coordinate duplicates via lat lon, then counts stratified by nonblank address and BIN
xy=d['latitude'].str.strip()+'|'+d['longitude'].str.strip()
vc=xy.value_counts()
print('\ncoordinate pair groups',len(vc),'duplicated groups',int((vc>1).sum()), 'rows in duplicate groups',int(vc[vc>1].sum()),'max',int(vc.max()))
print('coords with varying addresses',sum(d.groupby(xy)['address'].nunique()>1),'rows',sum(d.groupby(xy).size()[d.groupby(xy)['address'].nunique()>1]))
# IDs zero and location stats
for c in ['bin','bbl']:
 print(c,'zero rows',int(d[c].str.strip().isin(['0','0.0','']).sum()),'distinct nonzero',d.loc[~d[c].str.strip().isin(['0','0.0',''] ),c].nunique())
# geometry and coord consistency / missing labels
for col in ['geometry','address','facname','bin','bbl']:
 print(col, 'blank',int(d[col].str.strip().eq('').sum()))
# examples common repeated coordinates having diverse facilities; count varieties
m=d.assign(coord=xy).groupby('coord').filter(lambda g:len(g)>1)
groups=[]
for coord,g in m.groupby('coord'):
 if g.address.nunique()>1 or g.facname.nunique()>1 or g.bin.nunique()>1:
  groups.append((coord,len(g),g.address.nunique(),g.facname.nunique(),g.bin.nunique()))
print('repeated coords with variation',len(groups),'rows',sum(x[1] for x in groups),'examples',groups[:12])
