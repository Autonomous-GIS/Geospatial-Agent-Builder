import geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
a=gpd.read_file(os.path.join(D,'D02_regional.gpkg')); t=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg'))
print(a['FLD_ZONE'].value_counts(dropna=False).to_string())
print('\nsubtypes',a['ZONE_SUBTY'].value_counts(dropna=False).head(30).to_string())
print('\nDFIRM',a['DFIRM_ID'].value_counts().head(10).to_string())
print('\ntract columns pop sample',t[['GEOID','NAMELSAD','P1_001N','NAME_y']].head().to_string(index=False))
print('unique source',a.source_layer.value_counts().to_dict())
