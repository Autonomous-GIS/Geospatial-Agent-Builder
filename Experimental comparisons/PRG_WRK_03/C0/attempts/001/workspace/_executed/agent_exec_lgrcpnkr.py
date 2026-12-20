import os,pandas as pd
b=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(os.path.join(b,'hospitals.csv')); p=pd.read_csv(os.path.join(b,'county_population.csv'))
az=h[h.state.eq('AZ')]
print('AZ shape',az.shape,'status',az.status.value_counts(dropna=False).to_dict())
print('status/bed null')
print(az.groupby('status').agg(rows=('hospital_id','size'),bed_known=('beds','count'),bed_sum=('beds','sum')).to_string())
print('types',az.type.value_counts(dropna=False).to_string())
print('county pop AZ',p[p.state_fips.eq(4)].shape,p[p.state_fips.eq(4)][['GEOID','county_name','population_2024']].to_string(index=False))
print('Arizona state rows',az.county_fips.nunique(),'unique ids',az.hospital_id.nunique(),'negative beds', (az.beds<0).sum(),'zero',(az.beds==0).sum())
print('AZ status normalized variants',az.status.unique())