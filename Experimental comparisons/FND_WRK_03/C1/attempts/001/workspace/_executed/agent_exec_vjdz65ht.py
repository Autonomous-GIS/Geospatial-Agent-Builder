import geopandas as gpd,os,numpy as np,pandas as pd
D=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')).to_crs('EPSG:5070'); c=gpd.read_file(os.path.join(D,'counties.geojson')); c=c[c.STATEFP=='42'].to_crs('EPSG:5070');
tu=t.geometry.union_all(); cu=c.geometry.union_all(); print('tract/county union area km2',tu.area/1e6,cu.area/1e6,'symdiff',tu.symmetric_difference(cu).area/1e6,'tract outside county',tu.difference(cu).area/1e6,'county outside tract',cu.difference(tu).area/1e6,'intersection',tu.intersection(cu).area/1e6)
# sort land and population differences existing csv
W=os.environ['AGENT_WORKSPACE']; r=pd.read_csv(os.path.join(W,'county_reconciliation.csv')); print('land top absolute'); print(r.assign(abs=r.developed_land_difference_km2_tract_minus_county.abs()).nlargest(7,'abs')[['county_name','tract_developed_land_km2','independent_developed_land_km2','developed_land_difference_km2_tract_minus_county','developed_land_difference_pct_of_county']].to_string(index=False));print('land sum diff %',r.developed_land_difference_km2_tract_minus_county.sum()/r.independent_developed_land_km2.sum()*100)
print('population sum pct',(r.tract_population.sum()/r.population_2024.sum()-1)*100)
print('tract county association all key?',t.GEOID.str[:5].isin(c.GEOID).all())
