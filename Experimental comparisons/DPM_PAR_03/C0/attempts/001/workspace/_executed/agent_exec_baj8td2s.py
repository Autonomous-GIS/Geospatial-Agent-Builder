import geopandas as gpd,pandas as pd,os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(D/'acs_az.csv',dtype=str); g=gpd.read_file(D/'tracts_az.gpkg')
# all-component comparison
build='04'+a.county.str.zfill(3)+a.tract.str.zfill(6)
print('component mismatches', (build!=a.GEOID).sum(), 'state anomalies', (a.state!='04').sum())
# Pinal joins on geoid
ap=a[a.county=='021'].copy(); gp=g[g.COUNTYFP=='021'].copy()
print('pinal dimensions',len(ap),len(gp),'geoid match pairs',len(set(ap.GEOID)&set(gp.GEOID)), 'acs only',set(ap.GEOID)-set(gp.GEOID),'geo only',set(gp.GEOID)-set(ap.GEOID))
m=gp.merge(ap,on='GEOID',suffixes=('_geo','_acs'),how='outer',indicator=True)
print(m['_merge'].value_counts())
print('state disagreement', (m.STATEFP!=m.state).sum(),'county disagreement',(m.COUNTYFP!=m.county).sum(),'tract disagreement',(m.TRACTCE!=m.tract).sum())
print('Names',m[['NAME_geo','tract','NAME_acs']].head(4).to_string(index=False))
print('geometry valid', gp.geometry.is_valid.sum(), len(gp), 'empty',gp.geometry.is_empty.sum())
print('missing values',ap.isna().sum().to_dict())
print('acs all county id+geoid consistency', (('04'+a.county+a.tract)==a.GEOID).all())
print('pinal raw tract duplicate',ap.tract.duplicated().sum())
# Geo dimensions / bounds Pinal
print(gp.total_bounds)
