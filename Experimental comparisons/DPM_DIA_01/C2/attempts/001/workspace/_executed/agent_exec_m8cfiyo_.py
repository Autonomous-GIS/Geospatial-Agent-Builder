import geopandas as gpd,pandas as pd,numpy as np,os,pathlib
from shapely.ops import nearest_points
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); roads=gpd.read_file(root/'roads_wa.gpkg',layer='roads'); c=gpd.read_file(root/'counties.geojson'); k=c[c.GEOID.astype(str)=='53033'].to_crs(32610).geometry.iloc[0]
r=roads[roads.county_geoid=='53033'].copy().reset_index(drop=False).to_crs(32610)
# no intersection lines
no=r.loc[~r.intersects(k)].copy(); no['dist_m']=no.geometry.distance(k)
print('outside distance quantiles m',no.dist_m.quantile([0,.25,.5,.75,.9,.99,1]).to_dict())
print('no-intersect classes',no.MTFCC.value_counts().to_dict())
print('samples',no[['index','LINEARID','FULLNAME','RTTYP','MTFCC','dist_m']].head(15).to_dict('records'))
# lines intersecting boundary plus outside length by category
r['len_m']=r.length; r['inside_m']=r.geometry.intersection(k).length; r['out_m']=r.len_m-r.inside_m
print(r.groupby('MTFCC')[['len_m','inside_m','out_m']].sum().round().to_string())
print('discrepancy >100m',int((r.out_m>100).sum()), 'out >1km',int((r.out_m>1000).sum()))
# duplicates exact WKB
r0=roads[roads.county_geoid=='53033'].copy()
groups=r0.groupby(r0.geometry.map(lambda g:g.wkb),dropna=False)
dups=groups.filter(lambda x:len(x)>1)
print('duplicate geom records',len(dups),'groups',dups.geometry.map(lambda g:g.wkb).nunique())
print(dups[['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid']].head(16).to_string(index=False))
print('duplicate attribute-equivalent groups',sum(len(g.drop(columns='geometry').drop_duplicates())==1 for _,g in groups if len(g)>1))
