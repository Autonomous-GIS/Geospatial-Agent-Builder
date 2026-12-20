import rasterio, numpy as np, os, fiona, pandas as pd
p=os.environ['AGENT_DATA_DIR']
with rasterio.open(p+'/landcover_pa.tif') as ds:
 a=ds.read(1)
 vals,counts=np.unique(a,return_counts=True)
 print('values',list(zip(vals.tolist(),counts.tolist())))
with fiona.open(p+'/counties.geojson') as x:
 print('counties',len(x),'crs',x.crs, 'schema',x.schema)
 print('sample',dict(next(iter(x))['properties']))
d=pd.read_csv(p+'/county_population.csv')
pa=d[d.state_name.str.lower().eq('pennsylvania')]; print('pa county pops',len(pa),pa.head().to_string(index=False),pa.tail().to_string(index=False))