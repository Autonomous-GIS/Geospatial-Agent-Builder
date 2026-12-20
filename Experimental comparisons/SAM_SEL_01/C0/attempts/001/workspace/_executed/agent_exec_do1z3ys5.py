import geopandas as gpd,pandas as pd,os
from libpysal.weights import Queen,Rook
G=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_wa.gpkg')); G['GEOID']=G.GEOID.astype(str); K=G[G.COUNTYFP=='033'].copy()
A=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_wa.csv'),dtype={'GEOID':str}); K=K.merge(A[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID')
print(K[K.poverty_universe_est==0][['GEOID','NAME']].to_string(index=False))
for typ in [Queen,Rook]:
 w=typ.from_dataframe(K, ids='GEOID'); print(typ.__name__,len(w.neighbors),len(w.islands),w.islands, w.n_components, w.histogram[:5])