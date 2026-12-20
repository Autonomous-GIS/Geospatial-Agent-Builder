import geopandas as gpd, os, json, pandas as pd, numpy as np
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']
nta=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg'))
parks=gpd.read_file(os.path.join(D,'park_property_footprints_nyc.gpkg'))
print('nta',len(nta),'valid',nta.is_valid.sum(),'empty',nta.geometry.is_empty.sum(),'dups',nta.nta2020.duplicated().sum())
print('park boro B',sum(parks.borough=='B'),'valid',parks.is_valid.sum(),'empty',parks.geometry.is_empty.sum(),'retired',parks.retired.value_counts(dropna=False).to_dict())
print('all nta pop',nta.total_population_estimate.isna().sum(),nta.total_population_estimate.sum())
print('park semantics',parks.park_data_semantics.value_counts().to_dict())
print('utm metadata?')