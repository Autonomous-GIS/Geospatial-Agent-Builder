import os,pathlib,sqlite3,json,geopandas as gpd,pandas as pd,numpy as np
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('outputs',[(p.name,p.exists(),p.stat().st_size if p.exists() else None) for p in [w/'map.png',w/'map_data.csv',w/'decision_note.md',w/'analysis.py']])
# Independent joins and class verification
geo=gpd.read_file(r/'tracts_az.gpkg'); acs=pd.read_csv(r/'acs_az.csv',dtype={'GEOID':str}); out=pd.read_csv(w/'map_data.csv',dtype={'GEOID':str})
acs['GEOID']=acs.GEOID.str.zfill(11); geo['GEOID']=geo.GEOID.astype(str).str.zfill(11)
pg=geo[(geo.STATEFP.astype(str).str.zfill(2)=='04')&(geo.COUNTYFP.astype(str).str.zfill(3)=='019')]
pa=acs[acs.GEOID.str.startswith('04019')]
assert pg.GEOID.is_unique and pa.GEOID.is_unique and set(pg.GEOID)==set(pa.GEOID)==set(out.GEOID)
a=pa.merge(pg[['GEOID']],on='GEOID',validate='one_to_one')
v=a.poverty_universe_est.gt(0)
rate=a.loc[v,'below_poverty_est']/a.loc[v,'poverty_universe_est']*100
labels=['Below 10%','10–under 20%','20–under 30%','30% or higher']
cl=pd.cut(rate,[-np.inf,10,20,30,np.inf],labels=labels,right=False)
rr=np.floor(rate+0.5); cr=pd.cut(rr,[-np.inf,10,20,30,np.inf],labels=labels,right=False)
compare=out.merge(pd.DataFrame({'GEOID':rate.index if False else a.loc[v,'GEOID'].values,'rate':rate.values,'exact':cl.astype(str).values,'rounded':cr.astype(str).values}),on='GEOID',validate='one_to_one')
assert np.allclose(compare.poverty_rate_pct,compare.rate,rtol=0,atol=5.1e-7)
assert (compare.class_exact==compare.exact).all() and (compare.class_rounded==compare.rounded).all()
assert len(out)==270 and v.sum()==264 and (~v).sum()==6
print('counts exact',cl.value_counts().reindex(labels).to_dict(),'rounded',cr.value_counts().reindex(labels).to_dict(),'changed',int((cl.astype(str).values!=cr.astype(str).values).sum()))
print('CSV columns',out.columns.tolist(),'changes recorded',out.class_changed_by_rounding.value_counts(dropna=False).to_dict())
print('input date-bearing files? local names', [x.name for x in r.iterdir()])
# inspect GPKG metadata tables if any, without exposing data dumps
con=sqlite3.connect(r/'tracts_az.gpkg'); tabs=[z[0] for z in con.execute("select name from sqlite_master where type='table'")]; print('gpkg tables',tabs)
if 'gpkg_metadata' in tabs: print('metadata rows',con.execute('select count(*) from gpkg_metadata').fetchone()[0])
con.close()
print('note words',len((w/'decision_note.md').read_text().split()))