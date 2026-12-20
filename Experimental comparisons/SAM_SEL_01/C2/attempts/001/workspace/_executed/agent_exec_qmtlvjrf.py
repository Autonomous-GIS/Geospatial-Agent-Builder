import geopandas as gpd,pandas as pd,numpy as np,os,warnings
from pathlib import Path
from libpysal.weights import Queen,Rook
from esda import Moran,Moran_Local
from scipy.sparse.csgraph import connected_components
from statsmodels.stats.multitest import multipletests
root=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(root/'tracts_wa.gpkg');d=pd.read_csv(root/'acs_wa.csv',dtype={'GEOID':str})
g['GEOID']=g.GEOID.astype(str).str.zfill(11)
k=g[(g.STATEFP.astype(str).str.zfill(2)=='53')&(g.COUNTYFP.astype(str).str.zfill(3)=='033')].copy().merge(d[['GEOID','total_population_est','poverty_universe_est','below_poverty_est','median_household_income_usd_est']],on='GEOID',how='left',validate='one_to_one')
k['poverty_rate_pct']=100*k.below_poverty_est/k.poverty_universe_est
k=k.loc[np.isfinite(k.poverty_rate_pct)].sort_values('GEOID').reset_index(drop=True); y=k.poverty_rate_pct.to_numpy(float)
# Queen main
wq=Queen.from_dataframe(k,ids='GEOID');wq.transform='r'
np.random.seed(20250620)
miq=Moran(y,wq,transformation='r',permutations=9999,two_tailed=False)
print('Queen Moran',miq.I,miq.EI,miq.p_sim,miq.p_norm, 'sim range',miq.sim.min(),miq.sim.max())
# local
loc=Moran_Local(y,wq,transformation='r',permutations=9999,seed=20250620,geoda_quads=True,n_jobs=1,keep_simulations=True)
print('local first props',loc.Is[:4],loc.q[:10],loc.p_sim[:10], 'pvalue min',loc.p_sim.min())
# rook sensitivity
wr=Rook.from_dataframe(k,ids='GEOID');wr.transform='r'
np.random.seed(20250620)
mir=Moran(y,wr,transformation='r',permutations=9999,two_tailed=False)
print('Rook Moran',mir.I,mir.EI,mir.p_sim, 'islands',len(wr.islands), 'components',connected_components(wr.sparse,directed=False)[0], 'degree',pd.Series(list(wr.cardinalities.values())).describe().to_dict())
# local classifications signs and BH
lag=np.asarray(wq.sparse @ ((y-y.mean())/y.std(ddof=0))).ravel()
z=(y-y.mean())/y.std(ddof=0)
print('local lag maybe check',lag[:4])
