import pandas as pd, geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(p+'/tracts_az.gpkg'); h=pd.read_csv(p+'/hospitals.csv')
print('tract county counts',g.groupby(['STATEFP','COUNTYFP']).size().sort_values(ascending=False).head(15).to_dict())
print('h columns',h.columns.tolist(), 'shape',h.shape)
print(h.head(8).to_string(index=False,max_cols=20))
print(h.dtypes)
print('states',g.STATEFP.unique(),'tracts pinal',sum((g.STATEFP=='04')&(g.COUNTYFP=='021')))