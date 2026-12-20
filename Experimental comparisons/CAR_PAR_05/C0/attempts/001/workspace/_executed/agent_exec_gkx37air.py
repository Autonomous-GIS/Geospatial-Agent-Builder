import os, pandas as pd, geopandas as gpd, numpy as np, mapclassify
D=os.environ['AGENT_DATA_DIR']; ac=pd.read_csv(D+'/acs_wa.csv',dtype={'GEOID':str}); g=gpd.read_file(D+'/tracts_wa.gpkg'); ac['GEOID']=ac.GEOID.str.zfill(11); g['GEOID']=g.GEOID.str.zfill(11)
k=g[g.COUNTYFP=='033'].merge(ac,on='GEOID',how='left'); k['rate']=100*k.below_poverty_est/k.poverty_universe_est
v=k.rate.dropna().values
for c in [mapclassify.Quantiles(v,k=5),mapclassify.FisherJenks(v,k=5)]: print(type(c).__name__,np.round(c.bins,3),c.counts)
q=mapclassify.Quantiles(v,k=5);j=mapclassify.FisherJenks(v,k=5)
qt=set(k.loc[k.rate>q.bins[-2],'GEOID']); jt=set(k.loc[k.rate>j.bins[-2],'GEOID']);print('top',len(qt),len(jt),len(qt&jt),round(len(qt&jt)/len(qt|jt),3)); print('ranges',k[k.GEOID.isin(qt)].rate.min(),k[k.GEOID.isin(jt)].rate.min()); print('discordant',k[k.GEOID.isin(qt^jt)].rate.describe())