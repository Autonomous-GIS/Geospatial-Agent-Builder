import geopandas as gpd,pandas as pd,numpy as np,os
from libpysal.weights import Queen
root=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(root+'/tracts_wa.gpkg'); acs=pd.read_csv(root+'/acs_wa.csv',dtype={'GEOID':str}); a=a[a.GEOID.str.startswith('53033')].merge(acs[['GEOID','poverty_universe_est']],on='GEOID'); a=a[a.poverty_universe_est>0].reset_index(drop=True)
w=Queen.from_dataframe(a,silence_warnings=True,use_index=False)
print('components',w.n_components, {k:sum(np.asarray(w.component_labels)==k) for k in np.unique(w.component_labels)})
for c in np.unique(w.component_labels):
 inds=np.where(np.asarray(w.component_labels)==c)[0]
 print(c,len(inds), a.iloc[inds][['GEOID','NAME','INTPTLAT','INTPTLON']].head(15).to_string(index=False))