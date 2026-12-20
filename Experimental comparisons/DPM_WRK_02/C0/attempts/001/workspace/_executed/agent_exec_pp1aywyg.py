import geopandas as gpd, os, pandas as pd
p=os.path.join(os.environ['AGENT_WORKSPACE'],'maricopa_roads_by_tract.gpkg')
r=gpd.read_file(p,layer='road_segments')
print(r.groupby('MTFCC').agg(features=('LINEARID','size'),length_mi=('road_length_mi','sum')).to_string())
print('source road records in county layer unique count??',r.LINEARID.nunique())
print('csv first line',open(os.path.join(os.environ['AGENT_WORKSPACE'],'tract_road_inventory.csv')).readline().strip())