import geopandas as gpd, pathlib, os, pandas as pd
from shapely import intersection
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); cc=gpd.read_file(D/'counties.geojson'); cc=cc[cc.GEOID=='42027']
r=gpd.read_file(D/'roads_pa.gpkg',layer='roads',bbox=tuple(cc.total_bounds))
mask=cc.geometry.union_all()
hit=r.geometry.intersects(mask)
s=r.loc[hit].copy(); print('candidate',len(r),'hits',len(s),'zero?')
print('ids unique',s.LINEARID.nunique(), 'dup rows',s.LINEARID.duplicated().sum(), 'null id',s.LINEARID.isna().sum())
print('county codes',s.county_geoid.value_counts(dropna=False).head(20).to_dict())
print('state codes',s.state_code.value_counts(dropna=False).to_dict())
ints=intersection(s.geometry.array,mask)
print('intersection types',pd.Series([x.geom_type for x in ints]).value_counts().to_dict(),'empty',sum(x.is_empty for x in ints),'zero length geom',sum(x.length==0 for x in ints))
print('road IDs dup examples',s[s.LINEARID.duplicated(False)][['LINEARID','county_geoid','FULLNAME']].head(10).to_dict('records'))
