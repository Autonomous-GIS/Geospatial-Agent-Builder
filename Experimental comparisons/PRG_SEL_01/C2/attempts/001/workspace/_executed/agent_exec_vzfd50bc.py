import pyogrio, os, pandas as pd, numpy as np, time
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg')
start=time.time();
counts={}; nulls={}; vals={}; n=0; geoms={};
for df in pyogrio.read_dataframe(p,layer='roads',columns=['county_geoid','state_code','LINEARID','FULLNAME','RTTYP','MTFCC'], read_geometry=False, use_arrow=True, max_features=100000):
 pass
