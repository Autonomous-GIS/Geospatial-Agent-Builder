import geopandas as gpd, os, json, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']
nta=gpd.read_file(D+'/park_property_area_nta.gpkg')
parks=gpd.read_file(D+'/park_property_footprints_nyc.gpkg')
print('NTA borough counts',nta.boroname.value_counts(dropna=False).to_dict(),'rows',len(nta))
print('Brooklyn NTA',len(nta[nta.boroname.eq('Brooklyn')]))
print('NTA null/invalid',nta.geometry.isna().sum(),nta.geometry.is_valid.value_counts().to_dict())
print('park borough',parks.borough.value_counts(dropna=False).head(15).to_dict())
print('parks valid',len(parks), parks.geometry.isna().sum(),parks.geometry.is_valid.value_counts().to_dict())
for c in ['class','typecategory','subcategory','retired','park_data_semantics']:
 print(c, parks[c].value_counts(dropna=False).head(12).to_dict())
print('bk park rows', len(parks[parks.borough.eq('B')]))
print('unique park names', parks.loc[parks.borough.eq('B'),'name311'].nunique())
print('metadata files', [x for x in os.listdir(D) if x.endswith('json')])