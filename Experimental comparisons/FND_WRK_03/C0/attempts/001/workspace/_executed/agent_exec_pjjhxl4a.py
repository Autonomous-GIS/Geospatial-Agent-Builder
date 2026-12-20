import pandas as pd, numpy as np, os
p=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
acs=pd.read_csv(p+'/acs_pa.csv',dtype={'GEOID':str,'county':str,'tract':str})
acs['GEOID']=acs.GEOID.str.zfill(11); acs['county_geoid']=acs.GEOID.str[:5]
acs['total_population_est']=pd.to_numeric(acs.total_population_est,errors='coerce')
county_stats={gid:int(n) for (gid,),n in []}
tract_df=pd.DataFrame([{'GEOID':gid,'county_geoid':gid[:5],'tract_name':props['NAMELSAD']} for gid,g,props in tracts])
tract_df['developed_land_acres']=ct*900/4046.8564224
tract_df=tract_df.merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
county_map=pd.DataFrame([{'county_geoid':gid,'county_name':props['NAME']} for gid,g,props in counties])
tract_df=tract_df.merge(county_map,on='county_geoid',how='left',validate='many_to_one')
tract_agg=tract_df.groupby('county_geoid').agg(tract_population_acs_est=('total_population_est','sum'),tract_developed_land_acres=('developed_land_acres','sum'),tract_count=('GEOID','count')).reset_index()
ind_land=pd.DataFrame({'county_geoid':[x[0] for x in counties],'county_developed_land_acres':cc*900/4046.8564224})
cp=pd.read_csv(p+'/county_population.csv',dtype={'GEOID':str,'state_fips':str,'county_fips':str})
cp=cp[(cp.state_name=='Pennsylvania')].copy(); cp['county_geoid']=cp.GEOID.str.zfill(5)
rec=county_map.merge(tract_agg,on='county_geoid',validate='one_to_one').merge(ind_land,on='county_geoid',validate='one_to_one').merge(cp[['county_geoid','population_2024']],on='county_geoid',validate='one_to_one')
rec['population_difference_2024_minus_tract_acs']=rec.population_2024-rec.tract_population_acs_est
rec['population_difference_pct_of_tract_acs']=100*rec.population_difference_2024_minus_tract_acs/rec.tract_population_acs_est
rec['developed_land_difference_acres_county_minus_tract']=rec.county_developed_land_acres-rec.tract_developed_land_acres
rec['developed_land_difference_pct_of_tract']=100*rec.developed_land_difference_acres_county_minus_tract/rec.tract_developed_land_acres
print('sum pop',rec.tract_population_acs_est.sum(),rec.population_2024.sum(),'diff',rec.population_difference_2024_minus_tract_acs.sum())
print('tract dev vs county dev',rec.tract_developed_land_acres.sum(),rec.county_developed_land_acres.sum(),rec.developed_land_difference_acres_county_minus_tract.sum())
print('land large discrepancies\n',rec.reindex(rec.developed_land_difference_acres_county_minus_tract.abs().sort_values(ascending=False).index)[['county_name','tract_developed_land_acres','county_developed_land_acres','developed_land_difference_acres_county_minus_tract']].head(15).to_string(index=False))
print('pop largest\n',rec.reindex(rec.population_difference_pct_of_tract_acs.abs().sort_values(ascending=False).index)[['county_name','tract_population_acs_est','population_2024','population_difference_2024_minus_tract_acs','population_difference_pct_of_tract_acs']].head(8).to_string(index=False))
print('missing',tract_df.total_population_est.isna().sum(),rec.isna().sum().to_dict())