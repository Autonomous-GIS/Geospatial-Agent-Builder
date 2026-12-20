import os, pandas as pd, geopandas as gpd, subprocess, sys, hashlib, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
# independent arithmetic from original input, using explicit source state/county grouping
src=pd.read_csv(D/'acs_fl.csv',dtype={'state':'string','county':'string','GEOID':'string'})
src=src[src.state.eq('12')].copy()
for c in ['total_population_est','poverty_universe_est','below_poverty_est']: src[c]=pd.to_numeric(src[c],errors='raise')
src['GEOID_county']=src.state+src.county
agg=src.groupby('GEOID_county')[['total_population_est','poverty_universe_est','below_poverty_est']].sum().sort_index()
out=pd.read_csv(W/'fl_county_poverty.csv',dtype={'GEOID':'string'}).set_index('GEOID').sort_index()
print('independent_keys',len(agg),len(out),'matching_keys',agg.index.equals(out.index))
print('independent_values_match', agg.equals(out.loc[agg.index,agg.columns]))
print('recomputed rate max abs error',((100*out.below_poverty_est/out.poverty_universe_est)-out.poverty_rate_pct).abs().max())
print('input component mismatches',int((src.GEOID != src.state+src.county+src.GEOID.str[-6:]).sum()),'duplicates',int(src.GEOID.duplicated().sum()))
print('below>universe',int((src.below_poverty_est>src.poverty_universe_est).sum()),'integral count values',all((src[['total_population_est','poverty_universe_est','below_poverty_est']] % 1 == 0).all()))
print('files',[(f,(W/f).is_file(),(W/f).stat().st_size if (W/f).exists() else None) for f in ['fl_county_poverty.csv','fl_county_poverty.gpkg','poverty_pipeline.py','test_poverty_pipeline.py']])
t=subprocess.run([sys.executable,'-m','pytest','-q',str(W/'test_poverty_pipeline.py')],cwd=W,capture_output=True,text=True)
print('pytest',t.returncode,t.stdout.strip(),t.stderr[-1000:])