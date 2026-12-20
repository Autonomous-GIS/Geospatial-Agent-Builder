import geopandas as gpd, os, numpy as np, pandas as pd
D=os.environ['AGENT_DATA_DIR']; p=D+'/park_property_area_nta.gpkg'
g=gpd.read_file(p)
print(g.shape); print(g[['boroname','nta2020','ntaname','shape_area','park_property_m2','park_property_fraction','park_data_semantics']].head(8).to_string(index=False))
print(g.groupby('boroname').size())
print(g.groupby('boroname').park_property_fraction.describe().to_string())
print('nulls',g[['park_property_m2','park_property_fraction']].isna().sum())
print('semantics',g.park_data_semantics.value_counts(dropna=False).to_dict())
print('fraction range',g.park_property_fraction.min(),g.park_property_fraction.max())
print('negative/outbounds',((g.park_property_fraction<0)|(g.park_property_fraction>1)).sum())
print('fields non-identical',g[['nta2020','ntaname','boroname']].duplicated().sum())