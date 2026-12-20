import geopandas as gpd, os, json, pandas as pd
p=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(os.path.join(p,'roads_wa.gpkg')); tr=gpd.read_file(os.path.join(p,'tracts_wa.gpkg'))
c=json.load(open(os.path.join(p,'counties.geojson')))
king=[x for x in c['features'] if x['properties'].get('GEOID')=='53033']
print('roads',len(roads),'tracts',len(tr),'king county features',len(king))
print('county geoid counts',roads.county_geoid.value_counts().head(10).to_dict())
print('road types',roads.RTTYP.value_counts(dropna=False).to_dict())
print('mtfcc',roads.MTFCC.value_counts(dropna=False).to_dict())
print('King tracts',len(tr[tr.GEOID.str.startswith('53033')]))
print('King lines',len(roads[roads.county_geoid=='53033']))
print('null/empty geom',roads.geometry.isna().sum(),roads.geometry.is_empty.sum())
print('king polygon props',king[0]['properties'] if king else None)