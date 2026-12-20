import geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
parks=gpd.read_file(os.path.join(base,'park_property_footprints_nyc.gpkg'))
nta=gpd.read_file(os.path.join(base,'nta_brooklyn.gpkg'))
sch=gpd.read_file(os.path.join(base,'schools_brooklyn.gpkg'))
print('NTA names sample:',nta[['ntaname','nta2020']].sort_values('ntaname').to_string(index=False))
print('\nparks values', {c:parks[c].nunique(dropna=True) for c in ['borough','class','subcategory','name311']})
print('park borough frequencies', parks.borough.value_counts(dropna=False).head(10).to_dict())
print('Park nulls',parks[['name311','signname','borough','acres','class','subcategory']].isna().sum().to_dict())
print('School nulls',sch[['Name','ATS','Building_C','Location_C']].isna().sum().to_dict())
print('school names',sch.Name.head(8).tolist())
