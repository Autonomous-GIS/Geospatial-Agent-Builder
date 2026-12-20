import geopandas as gpd,pandas as pd,os
D=os.environ['AGENT_DATA_DIR']
for f in ['roads_wa.gpkg']:
 p=os.path.join(D,f); print(gpd.list_layers(p)); x=gpd.read_file(p,rows=2); print('crs',x.crs,'cols',x.columns.tolist()); print(x.drop(columns='geometry').to_dict('records')); print([g.geom_type for g in x.geometry])
a=pd.read_csv(os.path.join(D,'acs_wa.csv')); print('acs shape',a.shape,'cols',a.columns.tolist()); print(a.head(2).to_dict('records'))