import geopandas as gpd,pandas as pd,numpy as np,os,pathlib,json,hashlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(ws/'king_roads_reviewed.gpkg',layer='king_roads_reviewed')
print('schema',g.dtypes.astype(str).to_dict(),'geom',g.geom_type.value_counts().to_dict())
print('output counts',{'features':len(g),'vehicle':int(g.vehicle_candidate.sum()),'nonvehicle':int((~g.vehicle_candidate).sum()),'name_missing':int(g.qa_name_missing.sum()),'rttyp_missing':int(g.qa_rttyp_missing.sum()),'duplicate_geom_flagged':int(g.qa_exact_geom_duplicate.sum()),'boundary_clipped':int(g.boundary_clipped.sum()),'length_km':g.geometry.length.sum()/1000})
print('class',g.MTFCC.value_counts().sort_index().to_dict())
print('missing by class')
print(g.groupby('MTFCC').agg(n=('source_fid','size'),name_null=('qa_name_missing','sum'),rttyp_null=('qa_rttyp_missing','sum'),dup=('qa_exact_geom_duplicate','sum'),lengthkm=('clip_length_m',lambda x:x.sum()/1000)).round(3).to_string())
print('examples boundary clip',g.loc[g.boundary_clipped,['source_fid','LINEARID','FULLNAME','MTFCC','clip_length_m']].head(8).to_dict('records'))
print('audit rows',len(pd.read_csv(ws/'road_attribute_audit.csv')),'size', (ws/'road_attribute_audit.csv').stat().st_size)
print('county name geography',g.total_bounds)
for f in ['roads_wa.gpkg','counties.geojson']:
 h=hashlib.sha256()
 with open(root/f,'rb') as x:
  for chunk in iter(lambda:x.read(1024*1024),b''): h.update(chunk)
 print(f,'sha256',h.hexdigest())
