import geopandas as gpd,pandas as pd,numpy as np,os,json,inspect,time
from pathlib import Path
from libpysal.weights import Queen,Rook
from esda import Moran,Moran_Local
from scipy.sparse.csgraph import connected_components
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(root/'tracts_wa.gpkg');d=pd.read_csv(root/'acs_wa.csv',dtype={'GEOID':str})
g['GEOID']=g.GEOID.astype(str).str.zfill(11)
k=g[(g.STATEFP.astype(str).str.zfill(2)=='53')&(g.COUNTYFP.astype(str).str.zfill(3)=='033')].copy()
k=k.merge(d[['GEOID','total_population_est','poverty_universe_est','below_poverty_est','median_household_income_usd_est']],on='GEOID',how='left',validate='one_to_one')
k['poverty_rate_pct']=100*k.below_poverty_est/k.poverty_universe_est
k=k.loc[np.isfinite(k.poverty_rate_pct)].sort_values('GEOID').reset_index(drop=True)
y=k.poverty_rate_pct.to_numpy(float)
print('N',len(k),'rate stats',pd.Series(y).describe().to_dict(),'zero dropped',495-len(k))
w=Queen.from_dataframe(k,ids='GEOID')
print('queen n',w.n,'id order same',list(w.id_order)==k.GEOID.tolist(),'islands',w.islands,'components',connected_components(w.sparse,directed=False)[0], 'degrees',pd.Series(list(w.cardinalities.values())).describe().to_dict())
print('symmetrized?',w.asymmetries[:5], 'asymmetry count',len(w.asymmetries))
print('versions',__import__('libpysal').__version__,__import__('esda').__version__)
