import geopandas as gpd,pathlib,os
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(root/'counties.geojson')
row=c[c.GEOID.astype(str)=='42027']
print('rows',len(row),'attrs',row.drop(columns='geometry').to_dict('records'))
print('geom area',row.geometry.iloc[0].area if len(row) else None)
