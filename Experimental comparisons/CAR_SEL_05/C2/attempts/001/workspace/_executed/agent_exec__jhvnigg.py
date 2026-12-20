import os,pandas as pd, geopandas as gpd
b=os.environ['AGENT_DATA_DIR']; p=pd.read_csv(os.path.join(b,'county_population.csv')); print(p.columns.tolist()); print(p.head(8).to_string(index=False));
c=gpd.read_file(os.path.join(b,'counties.geojson')); az=c[c.STATEFP.astype(str).str.zfill(2)=='04']; print('AZ',len(az),az[['GEOID','NAME','CENSUSAREA']].to_string(index=False))
import fiona,collections
with fiona.open(os.path.join(b,'roads_az.gpkg'),layer='roads') as src:
 d=collections.Counter(); geos=collections.Counter();
 for f in src:
  q=f['properties']; d[q['MTFCC']]+=1; geos[q['county_geoid']]+=1
 print('MTFCC',d); print('geoids',len(geos),geos.most_common(5), 'invalid',set(geos)-set(az.GEOID))