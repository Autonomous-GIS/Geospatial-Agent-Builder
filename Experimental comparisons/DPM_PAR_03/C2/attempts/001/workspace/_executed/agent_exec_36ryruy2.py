import os,pathlib,pandas as pd, geopandas as gpd, re, json
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(r/'acs_az.csv',dtype='string'); g=gpd.read_file(r/'tracts_az.gpkg')
# construct component key preserving text
for c in ['state','county','tract','GEOID']: a[c+'_expected'] = None
comp=a.state+a.county+a.tract
print('component vs supplied GEOID unequal',int((comp!=a.GEOID).sum()))
print(a.loc[comp!=a.GEOID,['NAME','state','county','tract','GEOID']].to_string(index=False))
# GEOID structure internal relation and geo IDs cross source
print('ACS component length',a[['state','county','tract','GEOID']].apply(lambda x:x.str.len().value_counts().to_dict()).to_dict())
print('ACS base vs geometry GEOIDs',len(set(a.GEOID)&set(g.GEOID)),len(set(a.GEOID)-set(g.GEOID)),len(set(g.GEOID)-set(a.GEOID)))
# key mismatch records: locate same GEOID polygon but components differ, and component records
pinal_a=a[a.county=='021'].copy(); pinal_g=g[g.COUNTYFP=='021'].copy()
print('Pinal sizes',len(pinal_a),len(pinal_g),'same raw GEOIDs overlap',len(set(pinal_a.GEOID)&set(pinal_g.GEOID)))
print('Pinal differing keys component',pinal_a[(pinal_a.state+pinal_a.county+pinal_a.tract)!=pinal_a.GEOID][['NAME','state','county','tract','GEOID']].to_string(index=False))
print('ACS pinal IDs absent geom',sorted(set(pinal_a.GEOID)-set(pinal_g.GEOID)))
print('Geom pinal IDs absent ACS',sorted(set(pinal_g.GEOID)-set(pinal_a.GEOID)))
# all source NAME tract parsing checks
print('NAME patterns mismatch component tract')
def norm_tract_name(n):
 m=re.match(r'Census Tract ([^;]+);',str(n)); return m.group(1) if m else None
# coded tract to displayed decimal by numeric /100? tract 000201 -> 2.01
print('name mismatch count', sum(a.tract.apply(lambda t: (str(int(t[:4]))+'.'+t[4:] if t and t.isdigit() else None)) != a.NAME.map(norm_tract_name)))
# geo attributes discrepancies among matched IDs
m=pinal_a.merge(pinal_g[['GEOID','TRACTCE','NAME','NAMELSAD']],on='GEOID',suffixes=('_acs','_geo'),how='outer',indicator=True)
print('merge indicators',m._merge.value_counts().to_dict())
print('name geo vs acs mismatches',int(((m._merge=='both') & (m.NAME_acs.map(norm_tract_name)!=m.NAME_geo)).sum()))
print('rows',len(m))