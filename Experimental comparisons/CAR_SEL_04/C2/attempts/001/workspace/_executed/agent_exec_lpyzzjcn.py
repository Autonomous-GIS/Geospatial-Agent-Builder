import geopandas as gpd, pandas as pd, pyogrio, os, pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print(pyogrio.read_info(p/'roads_pa.gpkg',layer='roads'))
c=gpd.read_file(p/'counties.geojson',where="GEOID='42027'")
print('county',len(c), c[['GEOID','NAME','STATEFP','COUNTYFP']].to_dict('records'),c.crs,c.total_bounds,c.geometry.is_valid.tolist())
h=pd.read_csv(p/'hospitals.csv')
print('h rows',len(h), 'status',h.status.value_counts(dropna=False).to_dict(), 'PA Centre', h[(h.state=='PA')&(h.county_fips==42027)].to_dict('records'))
