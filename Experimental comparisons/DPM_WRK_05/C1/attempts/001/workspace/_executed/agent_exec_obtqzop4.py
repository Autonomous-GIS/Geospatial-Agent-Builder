import geopandas as gpd, pandas as pd, os, pathlib, numpy as np
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(D/'counties.geojson'); c=c[c.STATEFP=='53'].to_crs(5070)
r=gpd.read_file(D/'roads_wa.gpkg',where="state_code = 'WA'",engine='fiona').to_crs(5070)
union=c.geometry.union_all()
all_km=r.geometry.length.sum()/1000; inside_km=r.geometry.intersection(union).length.sum()/1000
print('road total km',all_km,'covered km',inside_km,'outside km',all_km-inside_km,'pct',100*inside_km/all_km)
# geom county attributed outside assigned county length
lookup=dict(zip(c.GEOID,c.geometry)); out=0; attributed=0
for geoid,geom in zip(r.county_geoid,r.geometry):
 attributed += geom.length
 county=lookup.get(str(geoid))
 if county is not None: out += geom.difference(county).length
print('all source length not in associated county fraction pct',100*out/attributed)
print('missing county geoid',r.county_geoid.isna().sum(), 'unexpected',set(r.county_geoid)-set(c.GEOID))
print('duplinearid features',r.LINEARID.duplicated().sum(),'unique ids',r.LINEARID.nunique(),'features',len(r))