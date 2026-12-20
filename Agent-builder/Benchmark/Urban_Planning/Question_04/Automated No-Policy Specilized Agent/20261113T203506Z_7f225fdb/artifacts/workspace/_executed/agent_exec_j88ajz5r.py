import os,geopandas as gpd,pandas as pd,numpy as np,json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
a=gpd.read_file(os.path.join(D,'bronx_housing_population_allocated.gpkg')); d=gpd.read_file(os.path.join(D,'bronx_housing_allocation_draft.gpkg'))
m=a.merge(d[['nta2020','hypothetical_new_units']],on='nta2020',suffixes=('_source','_draft'),validate='one_to_one')
rat=m.loc[m.hypothetical_new_units_source>0,'hypothetical_new_units_draft']/m.loc[m.hypothetical_new_units_source>0,'hypothetical_new_units_source']
print('idsets same',set(a.nta2020)==set(d.nta2020),'pop equal',a.set_index('nta2020').estimated_residents.equals(d.set_index('nta2020').estimated_residents),'geometry equal',a.set_index('nta2020').geometry.equals(d.set_index('nta2020').geometry))
print('ratios',rat.describe().to_dict(),'unique round',np.unique(np.round(rat,8)))
print('per all tail',m[['nta2020','estimated_residents','hypothetical_new_units_source','hypothetical_new_units_draft']].sort_values('hypothetical_new_units_source',ascending=False).head(10).to_string(index=False))
print('pop zero count',sum(a.estimated_residents==0),'pop > 0',sum(a.estimated_residents>0),'share count positive alloc',sum(a.hypothetical_new_units>0))
print('nonbronx? ids',m[m.nta2020.str.startswith('QN')][['nta2020','estimated_residents','hypothetical_new_units_source']].to_dict('records'))
# basic geospatial coverage mismatch using geometry equality by WKB; area issue not needed
print('geometry WKB identical matching',all(a.set_index('nta2020').geometry.loc[x].wkb==d.set_index('nta2020').geometry.loc[x].wkb for x in a.nta2020))