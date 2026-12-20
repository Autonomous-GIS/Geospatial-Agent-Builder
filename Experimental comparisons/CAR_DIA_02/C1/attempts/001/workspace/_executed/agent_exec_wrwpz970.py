import geopandas as gpd, pandas as pd, os
p=os.environ['AGENT_DATA_DIR']; r=gpd.read_file(os.path.join(p,'roads_az.gpkg'));r=r[r.county_geoid=='04005']
print('dups linearid',r.LINEARID.duplicated().sum(),'unique',r.LINEARID.nunique(),'rows',len(r))
r['wkb']=r.geometry.to_wkb(hex=True)
print('exact duplicate geometry rows',r.wkb.duplicated().sum(),'distinct geoms',r.wkb.nunique())
print('duplicates by mtfcc',r[r.wkb.duplicated(False)].groupby('MTFCC').size().to_dict())
# exact dup geom unique attributes distribution
print(r[r.wkb.duplicated(False)].groupby('wkb').agg(n=('LINEARID','size'),ids=('LINEARID','nunique'),types=('MTFCC','nunique'), fullnames=('FULLNAME','nunique')).sort_values('n',ascending=False).head(8).to_string())
