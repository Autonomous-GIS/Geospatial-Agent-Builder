import os, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; pp=gpd.read_file(os.path.join(D,'bronx_housing_population_allocated.gpkg')); eq=gpd.read_file(os.path.join(D,'bronx_housing_equal_nta_allocated.gpkg'))
print('sum school records by NTA',pp.school_record_count.sum(),'zero pop NTA count',int((pp.estimated_residents==0).sum()),'zero pop names',pp.loc[pp.estimated_residents==0,'nta2020'].tolist())
print('zero pop areas school records',pp.loc[pp.estimated_residents==0,['nta2020','school_record_count']].to_dict('records'))
print('schools count by 50 NTA: min max',pp.school_record_count.min(),pp.school_record_count.max(),'median',pp.school_record_count.median())
print('pop allocation per unit per capita range', (pp.hypothetical_new_units/pp.estimated_residents.replace(0,np.nan)).min(),(pp.hypothetical_new_units/pp.estimated_residents.replace(0,np.nan)).max())
print('same ratio nonzero deviation', (pp.hypothetical_new_units/pp.estimated_residents.replace(0,np.nan)).std())
print('equal scenario housing allocation against population pct changes summary', ((eq.hypothetical_new_units/eq.estimated_residents.replace(0,np.nan))*100).describe().round(2).to_dict())
print('equal zero pop units',eq.loc[eq.estimated_residents==0,'hypothetical_new_units'].sum())
print('data for zero pop + names')
print(pp.loc[pp.estimated_residents==0,['nta2020','school_record_count','hypothetical_new_units']].to_string(index=False))
# compare sum schools and duplicate point records
s=gpd.read_file(os.path.join(D,'schools_bronx.gpkg'))
print('school attrs counts',len(s),s.ATS.nunique(),s.Building_C.nunique(),s.Name.nunique(),s.geometry.nunique())
# identify high/low records per 10k and neighborhoods only positive population
x=pp.loc[pp.estimated_residents>0].copy(); x['count_per_10k']=x.school_record_count/x.estimated_residents*10000
print('positive-pop lowest',x.nsmallest(5,'count_per_10k')[['nta2020','estimated_residents','school_record_count','count_per_10k']].round(2).to_dict('records'))
print('positive-pop highest',x.nlargest(5,'count_per_10k')[['nta2020','estimated_residents','school_record_count','count_per_10k']].round(2).to_dict('records'))
print('per pop allocation units values',pp.hypothetical_new_units.describe().round(2).to_dict(),'equal',eq.hypothetical_new_units.describe().round(2).to_dict())