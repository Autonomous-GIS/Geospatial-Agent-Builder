import geopandas as gpd, shapely, pandas as pd, numpy as np, os
root=os.environ['AGENT_DATA_DIR']
r=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
king=r[r.county_geoid=='53033'].copy()
c=gpd.read_file(os.path.join(root,'counties.geojson'),where="STATEFP = '53'")
print('versions',gpd.__version__,pd.__version__,shapely.__version__)
print('king n',len(king),'null geom',king.geometry.isna().sum(),'empty',king.geometry.is_empty.sum(),'types',king.geom_type.value_counts().to_dict())
print('linearid dup rows',king.LINEARID.duplicated(keep=False).sum(),'unique',king.LINEARID.nunique(),'null',king.LINEARID.isna().sum())
print('county validity',c.geometry.is_valid.value_counts().to_dict(),'empty',c.geometry.is_empty.sum(),'types',c.geom_type.value_counts().to_dict())
print('county overlap pair?')
