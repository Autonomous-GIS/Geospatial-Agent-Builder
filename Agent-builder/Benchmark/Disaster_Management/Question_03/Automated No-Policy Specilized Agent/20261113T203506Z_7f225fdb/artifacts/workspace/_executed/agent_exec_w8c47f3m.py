import geopandas as gpd, pandas as pd, os
D=os.environ['AGENT_DATA_DIR']; fp=gpd.read_file(os.path.join(D,'ida_2021_lancaster_footprint.gpkg')).to_crs(26918); pop=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')).to_crs(26918); sch=gpd.read_file(os.path.join(D,'schools_lancaster_2021.gpkg')).to_crs(26918)
u=fp.geometry.union_all(); fp_area=u.area
print('footprint area km2',fp_area/1e6,'bounds',fp.total_bounds)
inter=pop[pop.intersects(u)].copy(); inter['int_area']=inter.geometry.intersection(u).area; inter['tract_area']=inter.geometry.area; inter['frac']=inter.int_area/inter.tract_area; inter['pop']=pd.to_numeric(inter.P1_001N); inter['est']=inter['pop']*inter.frac
print('tracts',len(inter)); print(inter[['GEOID','NAME_y','P1_001N','int_area','frac','est']].to_string(index=False)); print('sum est',inter.est.sum(),'tract pop sum',inter['pop'].sum(),'area overlap',inter.int_area.sum())
within=sch[sch.geometry.within(u)]; hits=sch[sch.intersects(u)]; print('school count',len(hits),hits[['NAME','CITY']].to_dict('records'))
# inspect gauge trend baseline
q=pd.read_csv(os.path.join(D,'conestoga_gauge_daily_2021.csv')); q['date']=pd.to_datetime(q.date); print(q.groupby(q.date.dt.month).discharge_cfs.agg(['min','median','max']).to_string())
print('Aug31-Sep3',q[q.date.between('2021-08-31','2021-09-03')].discharge_cfs.to_list())