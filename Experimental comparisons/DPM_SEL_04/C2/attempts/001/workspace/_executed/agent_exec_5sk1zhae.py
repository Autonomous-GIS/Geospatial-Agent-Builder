import os, pandas as pd, geopandas as gpd, json, math
from pathlib import Path
from shapely import from_wkt
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
art={n:ws/n for n in ['results.csv','decision_note.md','analysis.py']}
print({n:(p.exists(),p.stat().st_size if p.exists() else None) for n,p in art.items()})
r=pd.read_csv(art['results.csv'],dtype={'GEOID':'string'})
s=pd.read_csv(base/'acs_wa.csv',dtype='string')
g=gpd.read_file(base/'tracts_wa.gpkg',layer='tracts')
king=s[(s.state=='53')&(s.county=='033')].copy()
print('count output',len(r),'unique IDs',r.GEOID.nunique(),'dup',r.GEOID.duplicated().sum(),'geog IDs exact',set(r.GEOID)==set(g[g.COUNTYFP=='033'].GEOID))
print('source exact IDs',set(r.GEOID)==set(king.GEOID))
print('null income IDs',r.loc[~r.income_value_available,'GEOID'].tolist())
print('reported states',r.income_status.value_counts(dropna=False).to_dict())
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 x=pd.to_numeric(r[c],errors='coerce'); y=pd.to_numeric(king.set_index('GEOID').loc[r.GEOID,c],errors='coerce')
 print(c,'all_equal',x.reset_index(drop=True).equals(y.reset_index(drop=True)), 'nulls',x.isna().sum())
pop=pd.to_numeric(r.total_population_est,errors='coerce')
allp=pop.sum(); av=r.income_value_available.astype(bool); ex=r.exact_income_comparison_eligible.astype(bool)
print('pop totals',allp,pop[av].sum(),pop[ex].sum(),'counts',av.sum(),ex.sum(),'pct',av.mean(),pop[av].sum()/allp,ex.mean(),pop[ex].sum()/allp)
print('income special unique',r.loc[r.income_status.eq('250001_semantics_unverified'),'median_household_income_usd_est'].unique())
print('WKT rows',r.geometry_wkt_epsg4326.notna().sum(),'valid',sum(from_wkt(x).is_valid for x in r.geometry_wkt_epsg4326),'empty',sum(from_wkt(x).is_empty for x in r.geometry_wkt_epsg4326))
note=art['decision_note.md'].read_text(); print('note words',len(note.split()),'line IDs verified',all(x in note for x in ['53033011802','53033990100']))
print('note contains exact figures', all(x in note for x in ['2,282,004','2,287,171','2,193,603','88,401']))
