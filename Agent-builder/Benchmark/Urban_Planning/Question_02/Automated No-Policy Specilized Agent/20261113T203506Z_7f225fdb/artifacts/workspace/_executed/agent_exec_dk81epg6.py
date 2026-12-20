import os, json, geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
pop=gpd.read_file(os.path.join(D,'bronx_housing_population_allocated.gpkg'))
eq=gpd.read_file(os.path.join(D,'bronx_housing_equal_nta_allocated.gpkg'))
nta=gpd.read_file(os.path.join(D,'nta_bronx.gpkg'))
# ensure key unique and align
print('rows, unique keys',len(pop),pop.nta2020.nunique(),len(eq),eq.nta2020.nunique(),len(nta),nta.nta2020.nunique())
print('unmatched',set(pop.nta2020)^set(eq.nta2020),set(pop.nta2020)^set(nta.nta2020))
print('total pop',pop.estimated_residents.sum(),'total scenario',pop.hypothetical_new_units.sum(),eq.hypothetical_new_units.sum(),'equal distinct',eq.hypothetical_new_units.unique())
print('pop range',pop.estimated_residents.min(),pop.estimated_residents.max())
print('geom valid',pop.geometry.is_valid.sum(),len(pop),nta.geometry.is_valid.sum(),len(nta),'empty',pop.geometry.is_empty.sum())
print('summary alloc',pop.hypothetical_new_units.describe().to_dict(),eq.hypothetical_new_units.describe().to_dict())
