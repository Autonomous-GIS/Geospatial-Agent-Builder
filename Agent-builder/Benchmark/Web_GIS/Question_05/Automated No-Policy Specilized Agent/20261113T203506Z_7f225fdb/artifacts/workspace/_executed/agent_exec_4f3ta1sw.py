import geopandas as gpd,os,fiona
D=os.environ['AGENT_DATA_DIR']
for fn in ['schools_brooklyn.gpkg','nta_brooklyn.gpkg']:
 g=gpd.read_file(os.path.join(D,fn)); print(fn,len(g),g.geom_type.value_counts().to_dict(),list(g.columns)); print(g.head(3).drop(columns='geometry').to_dict('records')); print('bounds',g.total_bounds,'valid',g.geometry.is_valid.sum(),'empty',g.geometry.is_empty.sum())
g=gpd.read_file(os.path.join(D,'park_property_footprints_nyc.gpkg'))
print('parks bounds',g.total_bounds,'valid',g.geometry.is_valid.sum(),'empty',g.geometry.is_empty.sum())
for c in ['borough','class','typecategory','subcategory','name311','acres']:
 print(c,'null',g[c].isna().sum(),'unique',g[c].nunique(),'top',g[c].value_counts(dropna=False).head(8).to_dict())
print('parks file MB',os.path.getsize(os.path.join(D,'park_property_footprints_nyc.gpkg'))/1e6)
