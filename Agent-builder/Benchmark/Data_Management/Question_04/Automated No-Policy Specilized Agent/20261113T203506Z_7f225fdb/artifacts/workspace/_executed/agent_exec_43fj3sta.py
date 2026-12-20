import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'facilities_brooklyn.csv');d=pd.read_csv(p)
# basic frequency
freq=d.bin.value_counts(dropna=False)
print('bin n counts frequency distribution (number BINs having N records):')
print(freq.value_counts().sort_index().to_string())
print('zero bin records', (d.bin.astype(str).str.replace(',','').str.strip()=='0').sum(), 'unique coordinates total',d[['latitude','longitude']].drop_duplicates().shape[0])
print('unique exact geom',d.geometry.nunique(),'unique x/y',d[['xcoord','ycoord']].drop_duplicates().shape[0])
print('multirows sample grouped:')
for binid,n in freq[freq>1].sort_values(ascending=False).head(8).items():
 g=d[d.bin==binid]
 print('\nBIN',binid,'n',n,'names',g.facname.nunique(),'addresses',g.address.nunique(),'sources',g.datasource.nunique())
 print(g[['uid','facname','address','bbl','datasource','facgroup','facsubgrp','factype']].head(7).to_string(index=False))
print('\nzero bin examples')
print(d[d.bin.astype(str).str.replace(',','').str.strip()=='0'][['uid','facname','address','bbl','latitude','longitude','datasource','facgroup','factype']].head(15).to_string(index=False))