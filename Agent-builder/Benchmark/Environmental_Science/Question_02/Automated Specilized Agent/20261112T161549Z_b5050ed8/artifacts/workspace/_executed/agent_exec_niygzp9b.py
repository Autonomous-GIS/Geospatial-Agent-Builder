import os, json, glob
import pandas as pd
import rasterio, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
csv=pd.read_csv(glob.glob(D+'/*.csv')[0]); print(csv.to_string(index=False))
for f in glob.glob(D+'/*'):
 if f.endswith('.tif'):
  with rasterio.open(f) as ds:
   print('\n',os.path.basename(f), ds.crs, ds.bounds, ds.width,ds.height, ds.res, ds.nodata, ds.count)
   import numpy as np
   a=ds.read(1,masked=True); print('stats',a.min(),a.max(),a.mean(),np.ma.median(a), 'valid',a.count())
g=gpd.read_file(glob.glob(D+'/*.gpkg')[0]);print('\nGPKG',len(g),g.crs, g.columns.tolist()); print(g.head().to_string()); print(g.geom_type.value_counts())
state={'objective':'Compare supplied IDW raster surfaces using four versus eight neighboring 2024 PM2.5 monitors and identify assumptions most consequential for interpreting regional spatial patterns.', 'definitions':{'quantity':'PM2.5 concentration/value as represented by supplied raster; units and temporal aggregation to verify from inputs','comparison':'paired valid raster cells over common grid; descriptive spatial patterns, not causal/exposure inference'},'selected_method':'Inspect source method metadata, monitor attributes and raster grid; compare common-cell summaries, differences, gradients/patterns and any monitor support; validate grid/nodata/CRS and preserve the input support.', 'required_inputs':[{'path':os.path.basename(x),'provenance':'user-supplied project data','units':'inspect metadata/attributes'} for x in glob.glob(D+'/*')], 'verified_evidence':[], 'completed_operations':[], 'unresolved_assumptions':['IDW power, distance metric, temporal aggregation, raster extent/mask and units may or may not be described in provided metadata'], 'validation_gates':['Verify raster alignment, CRS, units/nodata and shared extent','Distinguish monitor observations from interpolated predictions','Quantify sensitivity between 4 and 8 neighbors without implying validation'], 'next_action':'Inspect metadata and calculate paired raster differences and regional structure.'}
with open(W+'/skill_task_state.json','w') as f: json.dump(state,f,indent=2)
print('state saved')