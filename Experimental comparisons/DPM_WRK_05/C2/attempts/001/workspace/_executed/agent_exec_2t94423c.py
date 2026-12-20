import geopandas as gpd,pandas as pd,pathlib,os,collections
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
c=gpd.read_file(D/'counties.geojson'); w=c[c.GEOID.astype(str).str.startswith('53')].copy()
p=pd.read_csv(D/'county_population.csv',dtype={'GEOID':str}); pw=p[p.GEOID.str.startswith('53')]
print('WA counties',len(w),'geoid unique',w.GEOID.nunique(), 'invalid',(~w.geometry.is_valid).sum(),'empty',w.geometry.is_empty.sum())
print(w[['GEOID','NAME','CENSUSAREA']].sort_values('GEOID').to_string(index=False))
print('population rows WA',len(pw),'unique',pw.GEOID.nunique(),'missing',set(w.GEOID)-set(pw.GEOID),'extra',set(pw.GEOID)-set(w.GEOID),'dups',pw.GEOID[pw.GEOID.duplicated()].tolist())
roads=gpd.read_file(D/'roads_wa.gpkg')
print('roads',len(roads),'invalid',(~roads.geometry.is_valid).sum(),'empty',roads.geometry.is_empty.sum(),'null',roads.geometry.isna().sum())
print('linearid repeat rows',roads.LINEARID.duplicated().sum(),'repeated id examples',roads[roads.LINEARID.duplicated(False)].groupby('LINEARID').size().describe().to_dict())
# exact identical geometry hashes and identical geometry+attrs, count duplicate records
wkb=roads.geometry.to_wkb(hex=True)
print('duplicate geometry rows',wkb.duplicated().sum(),'unique geom',wkb.nunique())
print('duplicate geometry and attrs rows',pd.concat([roads.drop(columns='geometry'),wkb.rename('wkb')],axis=1).duplicated().sum())
print('geoid key mismatches state/counties',roads.county_geoid.isin(set(w.GEOID)).mean(), 'unknown',roads.loc[~roads.county_geoid.isin(set(w.GEOID)),'county_geoid'].value_counts().head().to_dict())