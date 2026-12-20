import geopandas as gpd,os
D=os.environ['AGENT_DATA_DIR']; n=gpd.read_file(D+'/nta_bronx.gpkg'); p=gpd.read_file(D+'/bronx_housing_population_allocated.gpkg'); e=gpd.read_file(D+'/bronx_housing_equal_nta_allocated.gpkg');x=p.drop(columns='geometry').merge(n[['nta2020','ntaname']],on='nta2020');
for id in ['BX0803','BX1003','BX1203','BX0101','BX0102','BX0201','BX0491']:
 r=x[x.nta2020==id].iloc[0]; re=e[e.nta2020==id].iloc[0]; print(id,r.ntaname,'res',r.estimated_residents,'schools',r.school_record_count,'pop units',round(r.hypothetical_new_units),'equal',round(re.hypothetical_new_units))
print('borough ratio',484/1404779*10000)
