import pandas as pd,geopandas as gpd,pathlib,os
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); roads=gpd.read_file(r/'roads_wa.gpkg',columns=['LINEARID','county_geoid','geometry']); print('IDs dup',roads.LINEARID.duplicated().sum(),'selected',roads[roads.county_geoid.isin(['53033','53053'])].shape[0]);
acs=pd.read_csv(r/'acs_wa.csv',dtype={'GEOID':str}); acs['GEOID']=acs.GEOID.str.zfill(11); print(acs[acs.GEOID.str[:5].isin(['53033','53053'])].groupby(acs.GEOID.str[:5]).total_population_est.agg(['count','sum','median']).to_string())
