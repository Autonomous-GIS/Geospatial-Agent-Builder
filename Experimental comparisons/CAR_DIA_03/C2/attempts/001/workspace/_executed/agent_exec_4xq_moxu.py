import os,pandas as pd,json
b=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(b,'hospitals.csv'))
print('TX',df.state.value_counts().head(8).to_dict()); tx=df[(df.state=='TX') & (df.county_fips==48201)]
print('Harris rows',len(tx)); print(tx.to_string(index=False)); print('\nstatus',tx.status.value_counts(dropna=False).to_dict()); print('coords unique',tx[['latitude','longitude']].drop_duplicates().shape[0]); print('duplicate groups')
print(tx.groupby(['latitude','longitude'],dropna=False).size().sort_values(ascending=False).to_string())
print('county/state/fips combinations',df[(df.state=='TX') & (df.county.str.upper().str.contains('HARRIS'))][['state','county','county_fips']].drop_duplicates().to_string(index=False))
print('id duplicates',df.hospital_id.duplicated().sum())