import os, geopandas as gpd, pandas as pd
G=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/tracts_pa.gpkg')
for col in ['INTPTLAT','INTPTLON']:
 G[col+'_num']=pd.to_numeric(G[col],errors='coerce')
for col in ['INTPTLAT_num','INTPTLON_num']:
 print(col, G.nlargest(6,col)[['GEOID','NAME','COUNTYFP','TRACTCE',col]].to_string(index=False))
print('max bounds features')
for idx in G.geometry.bounds.nlargest(6,'maxy').index:
 print(G.loc[idx,['GEOID','NAME','COUNTYFP','INTPTLAT','INTPTLON']].to_dict(), G.geometry.iloc[idx].bounds)
print(G[['INTPTLAT','INTPTLON']].head())
