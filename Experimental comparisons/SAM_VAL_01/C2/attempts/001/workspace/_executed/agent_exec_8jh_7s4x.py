import os,pathlib,pandas as pd,numpy as np,geopandas as gpd
from scipy.stats import rankdata, spearmanr
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(W/'association_checks.csv')
d=pd.read_csv(D/'acs_wa.csv',dtype={'GEOID':str}); g=gpd.read_file(D/'tracts_wa.gpkg')
a=d[(d.state==53)&(d.county==33)].merge(g[g.STATEFP.eq('53')&g.COUNTYFP.eq('033')][['GEOID','INTPTLAT']],on='GEOID',validate='one_to_one')
a['INTPTLAT']=pd.to_numeric(a.INTPTLAT); cut=a.INTPTLAT.median(); a['poverty_rate']=a.below_poverty_est/a.poverty_universe_est.where(a.poverty_universe_est>0)
ok=np.isfinite(a.median_household_income_usd_est)&np.isfinite(a.poverty_rate)&(a.poverty_universe_est>0)&(a.below_poverty_est>=0)&(a.below_poverty_est<=a.poverty_universe_est)
checks=[]
for mask in [np.ones(len(a),bool),(a.INTPTLAT>=cut).to_numpy(),(a.INTPTLAT<cut).to_numpy()]:
 s=a.loc[ok.to_numpy()&mask]
 rho=np.corrcoef(rankdata(s.median_household_income_usd_est),rankdata(s.poverty_rate))[0,1]
 checks.append((len(s),rho))
print('Independent rank-correlation check (n,rho):',checks)
print('CSV rows',len(r),'matching n',r.n_tracts.tolist(),'rho',r.spearman_rho.tolist())
print('GEOID ids unique',d.GEOID.is_unique,g.GEOID.is_unique,'King geometry valid',g[g.STATEFP.eq('53')&g.COUNTYFP.eq('033')].geometry.is_valid.all())
print('Inputs columns (period metadata check):',d.columns.tolist())
print('note words',len((W/'decision_note.md').read_text().split()),'script/artifacts',[((W/n).name,(W/n).stat().st_size) for n in ['analysis.py','association_checks.csv','decision_note.md']])
