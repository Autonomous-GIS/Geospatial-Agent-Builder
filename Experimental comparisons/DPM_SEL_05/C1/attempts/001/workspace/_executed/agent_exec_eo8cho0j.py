import os,subprocess,pathlib,pandas as pd,geopandas as gpd
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True); print(p.returncode,p.stdout,p.stderr[:2000])
obs=pd.read_csv(w/'observations.csv',dtype={'state_fips':str,'county_fips':str,'county_source_geoid':str,'county_spatial_geoid':str})
sites=gpd.read_file(w/'sites.gpkg'); print('readback',len(obs),len(sites),sites.crs,'site ids unique',sites.site_id.is_unique,'obs unique',obs.observation_id.is_unique)
print('selected duration',obs[obs.comparison_usable].sample_duration.value_counts().to_dict())
print('assignment',obs.county_assignment_status.value_counts().to_dict(),'usable counties',obs.loc[obs.comparison_usable,'county_for_comparison'].nunique())
print('site geo conflict', (sites.county_source_geoid != sites.county_spatial_geoid).sum(),'coords',sites[['latitude','longitude']].isna().sum().to_dict())
