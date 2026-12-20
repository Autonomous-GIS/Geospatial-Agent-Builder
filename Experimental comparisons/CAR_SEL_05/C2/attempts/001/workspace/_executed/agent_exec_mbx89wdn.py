import os, geopandas as gpd, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_az.gpkg')
r=gpd.read_file(p,layer='roads',columns=['MTFCC','RTTYP','FULLNAME','county_geoid'])
print(r.groupby('MTFCC').agg(features=('MTFCC','size'),types=('RTTYP',lambda x:', '.join(sorted(set(str(v) for v in x)))),names=('FULLNAME',lambda x:' | '.join(str(v) for v in x.dropna().head(4)))).to_string())