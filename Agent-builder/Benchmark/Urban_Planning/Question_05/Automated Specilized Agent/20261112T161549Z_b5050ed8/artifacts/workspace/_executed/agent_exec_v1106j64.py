import os, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']
pp=gpd.read_file(os.path.join(D,'bronx_housing_population_allocated.gpkg'))
eq=gpd.read_file(os.path.join(D,'bronx_housing_equal_nta_allocated.gpkg'))
s=gpd.read_file(os.path.join(D,'schools_bronx.gpkg'))
print('school rows',len(s),'ATS unique',s.ATS.nunique(),'names unique',s.Name.nunique(),'building codes unique',s.Building_C.nunique(),'geographic counts',s.Geographic.value_counts(dropna=False).to_dict())
print('duplicate ATS',s.ATS.duplicated().sum(),'duplicate coordinates',s.geometry.duplicated().sum())
print('pop total',pp.estimated_residents.sum(),'units pop proportional',pp.hypothetical_new_units.sum(),'equal',eq.hypothetical_new_units.sum(),'NTA count',len(pp))
df=pp[['nta2020','estimated_residents','older_adult_share_pct','school_record_count','hypothetical_new_units']].merge(eq[['nta2020','hypothetical_new_units']],on='nta2020',suffixes=('_pop','_equal'))
df['schools_per_10000_residents']=df.school_record_count/df.estimated_residents*10000
df['units_per_1000_residents_pop']=df.hypothetical_new_units_pop/df.estimated_residents*1000
df['units_per_1000_residents_equal']=df.hypothetical_new_units_equal/df.estimated_residents*1000
df['schools_per_1000_new_units_pop']=df.school_record_count/df.hypothetical_new_units_pop*1000
df['schools_per_1000_new_units_equal']=df.school_record_count/df.hypothetical_new_units_equal*1000
print(df[['nta2020','estimated_residents','school_record_count','hypothetical_new_units_pop','hypothetical_new_units_equal','schools_per_10000_residents','units_per_1000_residents_pop','units_per_1000_residents_equal']].to_string(index=False))
print('medians crude schools / 10k',df.schools_per_10000_residents.median(), 'minmax',df.schools_per_10000_residents.min(),df.schools_per_10000_residents.max())
print('corr school / pop',df.school_record_count.corr(df.estimated_residents),'corr school per pop vs pop',df.schools_per_10000_residents.corr(df.estimated_residents))
print('pop allocation units range',df.hypothetical_new_units_pop.min(),df.hypothetical_new_units_pop.max(),'equal range',df.hypothetical_new_units_equal.min(),df.hypothetical_new_units_equal.max())
print('least crude school/pop:'); print(df.nsmallest(5,'schools_per_10000_residents')[['nta2020','estimated_residents','school_record_count','schools_per_10000_residents']].to_string(index=False))
print('most crude school/pop:'); print(df.nlargest(5,'schools_per_10000_residents')[['nta2020','estimated_residents','school_record_count','schools_per_10000_residents']].to_string(index=False))
print('units alter ratio: equal minmax',df.units_per_1000_residents_equal.min(),df.units_per_1000_residents_equal.max(),'population prop minmax',df.units_per_1000_residents_pop.min(),df.units_per_1000_residents_pop.max())