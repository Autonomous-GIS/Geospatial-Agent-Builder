import geopandas as gpd,pandas as pd,pathlib,os
r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
count=gpd.read_file(r/'counties.geojson'); print(count[count.GEOID.isin(['53033','53053'])][['GEOID','NAME','CENSUSAREA']])
roads=gpd.read_file(r/'roads_wa.gpkg'); print('roads',len(roads),'null',roads.geometry.isna().sum(),'empty',roads.geometry.is_empty.sum(),'geom',roads.geom_type.value_counts().to_dict()); print('county ids',roads.county_geoid.value_counts().head(12).to_dict());
t=gpd.read_file(r/'tracts_wa.gpkg'); print('tracts',len(t),'king/pierce',t[t.COUNTYFP.isin(['033','053'])].groupby('COUNTYFP').size().to_dict())
h=pd.read_csv(r/'hospitals.csv'); w=h[(h.state=='WA') & (h.status.astype(str).str.upper()=='OPEN')]; print('WA hospitals',h[h.state=='WA'].shape,'open',len(w)); print(w.groupby(['status','type']).size().to_string()); print(w[['hospital_id','name','county','latitude','longitude','type']].head(20).to_string(index=False))
p=pd.read_csv(r/'county_population.csv');print(p[(p.state_name=='Washington') & p.county_name.str.contains('King|Pierce',case=False)][['GEOID','county_name','population_2024']])
