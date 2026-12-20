import pandas as pd, os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
metro=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
x=D[(D.state=='TX')&D.county.isin(metro)].copy()
print(len(x),x.county.value_counts().sort_index().to_dict())
print('status',x.status.value_counts(dropna=False).to_dict())
print('missing',x[['latitude','longitude']].isna().any(axis=1).sum(),'dup coords',x.duplicated(['latitude','longitude']).sum())
print('range',x.latitude.min(),x.latitude.max(),x.longitude.min(),x.longitude.max())
print('county fips',x.groupby(['county','county_fips']).size().to_dict())
