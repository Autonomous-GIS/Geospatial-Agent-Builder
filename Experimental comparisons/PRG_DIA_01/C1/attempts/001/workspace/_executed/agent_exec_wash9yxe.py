import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_az.gpkg')
# pyogrio where filter
x=gpd.read_file(p, where="county_geoid = '04013'", columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
print(len(x), x.geometry.geom_type.value_counts().to_dict(), x.geometry.is_empty.sum(),x.geometry.is_valid.sum())
print(x.head(3)[['LINEARID','FULLNAME','RTTYP','MTFCC']].to_string(index=False))