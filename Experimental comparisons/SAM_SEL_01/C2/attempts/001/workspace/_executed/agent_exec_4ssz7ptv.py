import geopandas as gpd,pandas as pd,numpy as np,os,warnings
from pathlib import Path
from libpysal.weights import Queen,Rook
from esda import Moran_Local
from statsmodels.stats.multitest import multipletests
from scipy.sparse.csgraph import connected_components
root=Path(os.environ['AGENT_DATA_DIR']);g=gpd.read_file(root/'tracts_wa.gpkg');d=pd.read_csv(root/'acs_wa.csv',dtype={'GEOID':str});g['GEOID']=g.GEOID.astype(str).str.zfill(11)
k=g[(g.STATEFP.astype(str).str.zfill(2)=='53')&(g.COUNTYFP.astype(str).str.zfill(3)=='033')].copy().merge(d[['GEOID','total_population_est','poverty_universe_est','below_poverty_est','median_household_income_usd_est']],on='GEOID',how='left',validate='one_to_one');k['poverty_rate_pct']=100*k.below_poverty_est/k.poverty_universe_est;k=k.loc[np.isfinite(k.poverty_rate_pct)].sort_values('GEOID').reset_index(drop=True)
y=k.poverty_rate_pct.to_numpy(float);w=Queen.from_dataframe(k,ids='GEOID');w.transform='r';loc=Moran_Local(y,w,transformation='r',permutations=9999,seed=20250620,geoda_quads=True,n_jobs=1,keep_simulations=False)
z=(y-y.mean())/y.std(ddof=0);lag=np.asarray(w.sparse@z).ravel(); p=np.asarray(loc.p_sim); reject,q=multipletests(p,alpha=.05,method='fdr_bh')[:2]
# Map q using signs
quad=np.select([(z>0)&(lag>0),(z<0)&(lag>0),(z<0)&(lag<0),(z>0)&(lag<0)],['high-high','low-high','low-low','high-low'],default='on-mean')
print('q mapping cross',pd.crosstab(loc.q,quad).to_dict())
print('Local fdr significant',int(reject.sum()),'of',len(p),'BH adjusted min/max',q.min(),q.max())
print('class selected',pd.Series(quad[reject]).value_counts().to_dict())
print('local significant classes',pd.crosstab(pd.Series(quad,name='quadrant'),pd.Series(reject,name='fdr_sig')).to_string())
# component membership sizes and sample ids
ncomp, labels=connected_components(w.sparse,directed=False)
print('components',pd.Series(labels).value_counts().to_dict())
for c in np.unique(labels): print(c,k.loc[labels==c,'GEOID'].head(6).tolist(),k.loc[labels==c,'NAME'].head(6).tolist())
