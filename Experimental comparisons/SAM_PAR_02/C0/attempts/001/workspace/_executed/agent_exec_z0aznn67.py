import os,pandas as pd,geopandas as gpd
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv'); c=gpd.read_file(p+'/counties.geojson');
print('states',h.state.value_counts().head(5).to_dict(),'TX rows',sum(h.state=='TX'))
tx=c[(c.STATEFP=='48') | (c.STATEFP==48)].copy(); print('tx county',len(tx),tx.crs)
print(tx[tx.NAME.str.contains('Harris',case=False)][['GEOID','NAME']].to_string(index=False))
print('coord range tx',h[h.state=='TX'][['latitude','longitude']].describe().round(3).to_dict())