import pandas as pd, geopandas as gpd, os, numpy as np
base=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(os.path.join(base,'facilities_brooklyn.csv'),low_memory=False); g=gpd.read_file(os.path.join(base,'nta_brooklyn.gpkg'))
print('coord sentinels lat lon',((d.latitude==0)&(d.longitude==0)).sum(),'lat zero', (d.latitude==0).sum(),'lon zero',(d.longitude==0).sum())
valid=(d.latitude.between(40,41)&d.longitude.between(-75,-73))
print('valid approx bbox',valid.sum(),'invalid',len(d)-valid.sum(),'all both zero among invalid',(((d.latitude==0)&(d.longitude==0)) & ~valid).sum())
print('out-of-bound rows sample',d.loc[~valid,['uid','facname','latitude','longitude','nta2020','xcoord','ycoord']].head(8).to_string(index=False))
print('nta codes boundary missing',sorted(set(d.nta2020)-set(g.nta2020)))
print('boundary no csv codes',sorted(set(g.nta2020)-set(d.nta2020)))
print('csv ntas assigned count',d.nta2020.nunique(), 'boundary count',g.nta2020.nunique())
print('capacity',d.capacity.describe(percentiles=[.5,.9,.95,.99]).to_dict(),'zero', (d.capacity==0).sum(),'positive',(d.capacity>0).sum(),'negative',(d.capacity<0).sum())
print('captype',d.captype.value_counts(dropna=False).head(10).to_dict())
print('optype null and breakdown',d.optype.value_counts(dropna=False).to_dict())
print('datasources',d.datasource.nunique(),'nulls',d.datasource.isna().sum(),'date-like cols',[c for c in d if 'date' in c.lower() or 'year' in c.lower()])
print('subset counts by fields');
for c in ['facgroup','facsubgrp','factype']:
 print(c,'null',d[c].isna().sum())
print('nta 72 unique but boundaries?',d.nta2020.value_counts().tail(10).to_dict())
