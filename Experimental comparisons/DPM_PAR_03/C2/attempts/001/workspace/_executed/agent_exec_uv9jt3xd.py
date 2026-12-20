import os,pathlib,pandas as pd, geopandas as gpd,re,collections
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(r/'acs_az.csv',dtype='string'); g=gpd.read_file(r/'tracts_az.gpkg')
def label_decimal(t):
 x=int(t); return str(x//100)+ ('.'+f'{x%100:02d}' if x%100 else '')
def nm(n):
 z=re.match(r'^Census Tract ([^;]+); ([^;]+); Arizona$',n); return z.groups() if z else (None,None)
tractlabel=a.tract.map(label_decimal)
parsed=a.NAME.map(lambda x:nm(x)[0])
countylabel=a.NAME.map(lambda x:nm(x)[1])
print('tract label mismatch canonical',int((tractlabel!=parsed).sum()))
print('county text unique names per county code')
print(a.groupby('county').apply(lambda d: sorted(d.NAME.map(lambda x:nm(x)[1]).unique()), include_groups=False).to_dict())
# Find why naive mismatch and compare formatting variants
bad=(a.tract.apply(lambda t: str(int(t[:4]))+'.'+t[4:] if t and t.isdigit() else None)!=parsed)
print('naive examples',a.loc[bad,['tract','NAME']].head(20).to_string(index=False))
# Pinal QA
p=a[a.county=='021']
print('Pinal missing acs attributes',p[['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 x=pd.to_numeric(p[c],errors='coerce'); print(c,'min/max',x.min(),x.max(),'sum',x.sum())
P=p.assign(pop=pd.to_numeric(p.total_population_est),univ=pd.to_numeric(p.poverty_universe_est),poor=pd.to_numeric(p.below_poverty_est))
print('poverty bounds violations',int(((P.poor>P.univ)|(P.univ>P.pop)).sum()),'pop/universe equality',int((P.univ==P.pop).sum()))
pg=g[g.COUNTYFP=='021']
print('geom valid',pg.geometry.is_valid.sum(), 'empty',pg.geometry.is_empty.sum(), 'null',pg.geometry.isna().sum(), 'CRS', pg.crs)
print('geom duplicate id',pg.GEOID.duplicated().sum())
print('pinal area water sums',pg.ALAND.sum(),pg.AWATER.sum())
