import os, json, fiona, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
files=['ida_2021_lancaster_footprint.gpkg','lancaster_2020_population_tracts.gpkg','schools_lancaster_2021.gpkg']
for fn in files:
 p=os.path.join(D,fn)
 print('\n',fn, fiona.listlayers(p))
 for lyr in fiona.listlayers(p):
  with fiona.open(p,layer=lyr) as c:
   print(' layer',lyr,'features',len(c),'crs',c.crs,'schema',c.schema)
   for x in list(c)[:2]: print(dict(x['properties']), x['geometry']['type'] if x['geometry'] else None)
state={'objective':'Estimate residents and public schools within documented 2021 Ida flood footprint in Lancaster study area.','definitions':{'residents':'Residents represented by 2020 population tract counts; estimate using fractional tract area inside flood footprint unless data support more detailed allocation.','public_schools':'School points/locations spatially within or intersecting footprint, using feature attributes for public status.'},'selected_method':'Inspect provided geospatial source layers; compute footprint overlap; area-weight tract population for screening estimate and spatially count public-school locations. Validate CRS, geometry, counts, and boundary predicates.','required_inputs':[{'path':os.path.join(D,'ida_2021_lancaster_footprint.gpkg'),'date':'2021 documented flood footprint','units':'polygon','provenance':'provided source data'}, {'path':os.path.join(D,'lancaster_2020_population_tracts.gpkg'),'date':'2020','units':'tract population counts','provenance':'provided source data'}, {'path':os.path.join(D,'schools_lancaster_2021.gpkg'),'date':'2021','units':'school point locations','provenance':'provided source data'}],'verified_evidence':[],'completed_operations':[],'unresolved_assumptions':['Population distribution within each census tract is assumed uniform if using area weighting; this is a screening estimate, not a resident-level exposure count.'],'validation_gates':['Confirm layers, attributes, CRS, geometry validity.','Check tract overlap allocation totals and school boundary/intersection rules.'],'next_action':'Inspect layer metadata and execute overlay/count.'}
with open(os.path.join(W,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
