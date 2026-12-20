import geopandas as gpd,pandas as pd,os,pathlib,collections
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); roads=gpd.read_file(r/'roads_wa.gpkg')
d=roads[roads.LINEARID.duplicated(keep=False)].copy(); print('duplicate rows',len(d),'unique ids',d.LINEARID.nunique(),'group size',d.groupby('LINEARID').size().value_counts().to_dict())
print('dup IDs same geom groups',(d.groupby('LINEARID').geometry.apply(lambda s: s.nunique()).eq(1)).sum(),'different', (d.groupby('LINEARID').geometry.apply(lambda s:s.nunique()).gt(1)).sum())
print(d.groupby('county_geoid').size().sort_values(ascending=False).head().to_dict());
print(d.head(12)[['LINEARID','county_geoid','FULLNAME','MTFCC']].to_string(index=False))
