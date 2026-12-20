import geopandas as gpd, pathlib, os, json, fiona, pandas as pd, math
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
files={'parks':('park_property_footprints_nyc.gpkg','park_property_footprints_nyc'), 'schools':('schools_brooklyn.gpkg','schools_brooklyn'), 'neighborhoods':('nta_brooklyn.gpkg','nta_brooklyn')}
for name,(fn,ly) in files.items():
 src=gpd.read_file(D/fn,layer=ly); out=gpd.read_file(W/f'{name}.geojson')
 print(name,'count',len(src),len(out),'crs',str(out.crs),'geom_equal',all(a.equals_exact(b,0) for a,b in zip(src.geometry,out.geometry)),'ids:',(src[':id'].tolist()==out[':id'].tolist() if ':id' in src else 'n/a'))
 print('fieldsets equal',set(src.columns)-{'geometry'}==set(out.columns)-{'geometry'})
 # compare normalized properties, null and date values as serialized
 diffs=[]
 for col in src.columns:
  if col=='geometry': continue
  for i,(a,b) in enumerate(zip(src[col],out[col])):
   if pd.isna(a):
    if not pd.isna(b): diffs.append((i,col,str(a),str(b)))
   else:
    av=a.isoformat() if isinstance(a,pd.Timestamp) else a
    bv=b.isoformat() if isinstance(b,pd.Timestamp) else b
    if isinstance(av,(int,float)) and isinstance(bv,(int,float)):
     if float(av)!=float(bv):diffs.append((i,col,str(av),str(bv)))
    elif str(av)!=str(bv):diffs.append((i,col,str(av),str(bv)))
 print('attribute mismatches',len(diffs),diffs[:3])
