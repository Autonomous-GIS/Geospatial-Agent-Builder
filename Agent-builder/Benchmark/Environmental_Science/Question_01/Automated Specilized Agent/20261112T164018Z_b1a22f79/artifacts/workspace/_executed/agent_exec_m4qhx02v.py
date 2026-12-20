import os,pandas as pd,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in ['pm25_2024_eligible_monitors.gpkg','pm25_screen_grid.gpkg']:
 x=gpd.read_file(os.path.join(D,f)); print('\n',f,x.shape,x.crs,x.geom_type.value_counts().to_dict()); print(x.columns.tolist()); print(x.drop(columns='geometry').head(5).to_dict('records'))
print('\nmethods')
m=pd.read_csv(os.path.join(D,'epa_2024_interpolation_methods.csv')); print(m.shape,m.columns.tolist()); print(m.to_string(index=False))