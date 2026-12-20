import geopandas as gpd, pathlib, os, fiona, json
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for fn in ['schools_brooklyn.gpkg','nta_brooklyn.gpkg']:
 p=D/fn; layer=fiona.listlayers(p)[0]; g=gpd.read_file(p,layer=layer)
 print(fn,len(g),g.crs,g.geom_type.value_counts().to_dict(),g.total_bounds.tolist())
 print('columns',list(g.columns))
 print(g.drop(columns='geometry').head(4).to_dict('records'))
 if 'nta2020' in g: print('nta duplicate id',g.nta2020.duplicated().sum(),'neighborhoods',g.ntaname.nunique())
 if 'school' in fn: print('null counts',g.drop(columns='geometry').isna().sum().sort_values(ascending=False).head(15).to_dict())
