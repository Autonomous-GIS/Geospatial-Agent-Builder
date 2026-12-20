import os, pandas as pd, numpy as np, geopandas as gpd
from libpysal.weights import Queen,KNN
from esda import Moran
p=os.environ['AGENT_WORKSPACE']+'/results.csv'; d=pd.read_csv(p); t=d[d.record_type=='tract'].sort_values('GEOID'); print(t[['GEOID','developed_pixels','valid_pixels','developed_share']].describe().to_string()); print(t.nsmallest(8,'valid_pixels')[['GEOID','developed_pixels','valid_pixels','developed_share']].to_string(index=False)); print(t.nlargest(8,'developed_share')[['GEOID','developed_pixels','valid_pixels','developed_share']].to_string(index=False))
g=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/tracts_az.gpkg'); g=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].sort_values('GEOID').reset_index(drop=True); w=Queen.from_dataframe(g, ids=list(range(len(g)))); w.transform='R'; y=t.developed_share.to_numpy(); mi=Moran(y,w,permutations=99); print('esda I',mi.I,'EI',mi.EI,'p',mi.p_sim, 'maxcard',max(w.cardinalities.values()),'card', sorted(w.cardinalities.values())[-10:]);
