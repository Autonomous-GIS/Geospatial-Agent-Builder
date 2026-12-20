import os,sqlite3,pandas as pd, json
base=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(base,'facilities_brooklyn.csv'),low_memory=False)
con=sqlite3.connect(os.path.join(base,'nta_brooklyn.gpkg'))
print('gpkg contents',pd.read_sql('select table_name,data_type,srs_id,min_x,min_y,max_x,max_y from gpkg_contents',con).to_string(index=False))
print('geom cols',pd.read_sql('select * from gpkg_geometry_columns',con).to_string(index=False))
print('csv top category',df.facgroup.value_counts(dropna=False).head(15).to_dict())
for col in ['boro','borocode','nta2010','nta2020','facdomain','datasource','facsubgrp','factype','optype']:
 print('\n',col,'unique',df[col].nunique(dropna=False),'top',df[col].value_counts(dropna=False).head(12).to_dict())
print('geometry distinct start',df.geometry.head(3).tolist())
