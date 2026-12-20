import geopandas as gpd,json,os,collections,pandas as pd
from shapely.geometry import shape
D=os.environ['AGENT_DATA_DIR']; geom=shape(next(x for x in json.load(open(os.path.join(D,'counties.geojson')))['features'] if x['properties']['GEOID']=='42027')['geometry'])
r=gpd.read_file(os.path.join(D,'roads_pa.gpkg'),bbox=geom.bounds)
h=r[r.intersects(geom)].copy().reset_index(drop=True)
print('rows',len(h),'null IDs',h.LINEARID.isna().sum(),'blank',h.LINEARID.eq('').sum(),'unique ids',h.LINEARID.nunique())
c=h.groupby('LINEARID',dropna=False).size()
print('duplicate ids',int((c>1).sum()),'records in dup groups',int(c[c>1].sum()),'max records/id',c.max())
d=h[h.LINEARID.isin(c[c>1].index)].copy()
# group distributions attribute patterns
for col in ['FULLNAME','RTTYP','MTFCC','state_code','county_geoid']:
 q=d.groupby('LINEARID')[col].nunique(dropna=False)
 print(col,'groups varying',int((q>1).sum()),'max distinct',q.max())
# duplicate stats exact geom
for lid,g in d.groupby('LINEARID'):
 pass
print('duplicate groups by counts',c[c>1].value_counts().sort_index().to_dict())
# Count groups with same geom duplicate
ex=d.assign(wkb=d.geometry.apply(lambda x:x.wkb_hex)).groupby('LINEARID').wkb.nunique()
print('geom distinct groups >1',int((ex>1).sum()),'exact same geometry rows groups',int((ex==1).sum()))