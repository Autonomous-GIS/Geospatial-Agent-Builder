import os,json
from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
s=gpd.read_file(D/'park_property_area_nta.gpkg'); d=gpd.read_file(D/'park_space_draft_map.gpkg')
print(s[['boroname','borocode','nta2020','ntaname','shape_area','park_property_m2','park_property_fraction','park_data_semantics','geography_support']].head(12).to_string(index=False))
print('borough counts',s.boroname.value_counts().to_dict())
print('draft',d.mapped_park_area.describe(percentiles=[.25,.5,.75,.9,.95,.99]).to_dict())
print('source fraction',s.park_property_fraction.describe(percentiles=[.25,.5,.75,.9,.95,.99]).to_dict())
print('semantics',s.park_data_semantics.value_counts(dropna=False).to_dict())
print('support',s.geography_support.value_counts(dropna=False).to_dict())
print('crs',s.crs,'valid',s.geometry.is_valid.sum(),len(s),'null',s.geometry.isna().sum())
