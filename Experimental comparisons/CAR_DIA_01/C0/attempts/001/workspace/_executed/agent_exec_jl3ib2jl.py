import pandas as pd,os
p=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(p+'/hospitals.csv'); names=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']; fs=[48085,48113,48121,48139,48231,48251,48257,48367,48397,48439,48497]
a=d[(d.state=='TX')&d.county.isin(names)]; b=d[(d.state=='TX')&d.county_fips.isin(fs)]
print('name-only',a[~a.hospital_id.isin(b.hospital_id)][['hospital_id','county','county_fips','latitude','longitude']].to_string(index=False))
print('fips-only',b[~b.hospital_id.isin(a.hospital_id)][['hospital_id','county','county_fips','latitude','longitude']].to_string(index=False))
print('fips counts',b.groupby('county_fips').size().to_dict())