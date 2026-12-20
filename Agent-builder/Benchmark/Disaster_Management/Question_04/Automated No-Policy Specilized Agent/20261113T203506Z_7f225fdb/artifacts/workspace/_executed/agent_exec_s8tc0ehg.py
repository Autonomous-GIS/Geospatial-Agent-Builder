import os, geopandas as gpd, pandas as pd, fiona, json
b=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
for fn in os.listdir(b):
 p=os.path.join(b,fn)
 print('\n',fn)
 if fn.endswith('.gpkg'):
  with fiona.open(p) as src:
   print('driver',src.driver,'crs',src.crs,'crs_wkt_prefix',str(src.crs_wkt)[:100],'features',len(src),'schema',src.schema)
 else: print(pd.read_csv(p).to_dict('records'))
# IDs, geometry, and alternate equal-area validation
T0=gpd.read_file(os.path.join(b,'lancaster_2020_population_tracts.gpkg'))
F0=gpd.read_file(os.path.join(b,'ida_2021_lancaster_footprint.gpkg'))
print('duplicate GEOID',T0.GEOID.duplicated().sum(),'tract valid',T0.geometry.is_valid.all(),'footprint valid',F0.geometry.is_valid.all(),'gridcodes',F0.gridcode.unique())
for epsg in [26918,5070]:
 T=T0.to_crs(epsg); F=F0.to_crs(epsg); U=F.geometry.union_all(); p=pd.to_numeric(T.P1_001N)
 intr=T.geometry.intersection(U).area; vals=p*intr/T.geometry.area
 print(epsg,'bounds',F.total_bounds,'footprint_union_km2',U.area/1e6,'intersect_tracts',(intr>0).sum(),'estimate',vals.sum(),'sum tract area',T.geometry.area.sum()/1e6,'max fraction',(intr/T.geometry.area).max())
# artifact check
print('artifact csv')
print(pd.read_csv(os.path.join(w,'lancaster_flood_exposure_tract_overlay.csv')).to_string(index=False))
state=json.load(open(os.path.join(w,'skill_task_state.json')))
print('validation gates',state['validation_gates'])