import os, geopandas as gpd, pandas as pd
base=os.environ['AGENT_DATA_DIR']; n=gpd.read_file(os.path.join(base,'nta_brooklyn.gpkg')); s=gpd.read_file(os.path.join(base,'schools_brooklyn.gpkg')); a=gpd.read_file(os.path.join(base,'school_summary_a.gpkg')); b=gpd.read_file(os.path.join(base,'school_summary_b.gpkg'))
print('NTA geometries valid',n.geometry.is_valid.all(),'empty',n.geometry.is_empty.sum(),'unique IDs',n.nta2020.nunique(),'summary ID sets match',set(n.nta2020)==set(a.nta2020)==set(b.nta2020))
for nm,z in [('A',a),('B',b)]:
  m=n[['nta2020','geometry']].merge(z[['nta2020','geometry']],on='nta2020',suffixes=('_nta','_sum'))
  print(nm,'geometries topologically equal',sum(x.equals(y) for x,y in zip(m.geometry_nta,m.geometry_sum)),'of',len(m))
d=n[['nta2020','ntaname']].merge(a[['nta2020','school_count']].rename(columns={'school_count':'A'}),on='nta2020').merge(b[['nta2020','school_count']].rename(columns={'school_count':'B'}),on='nta2020')
print('Changed locations:')
print(d.loc[d.B!=d.A,['nta2020','ntaname','A','B']].to_string(index=False))
print('source record duplicate fields:')
for c in ['ATS','Building_C','Location_C','Name']:
 print(c,'unique',s[c].nunique(),'duplicates',s[c].duplicated().sum(),'missing',s[c].isna().sum())
print('counts by record IDs: total',len(s),'unique ATS',s.ATS.nunique())
