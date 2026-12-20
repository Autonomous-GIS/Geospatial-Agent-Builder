import pandas as pd,os,json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'); d=pd.read_csv(p)
x=d[(d.state=='WA') & (d.county_fips==53033)]
print('county rows',len(x),'states/county',x[['state','county','county_fips']].drop_duplicates().to_dict('records'))
print(x.to_string(index=False))
print('status',x.status.value_counts(dropna=False).to_dict())
print('beds',x.beds.describe().to_dict(), 'missing',x.beds.isna().sum())
print('exact coordinate groups')
print(x.groupby(['latitude','longitude']).size().loc[lambda z:z>1].to_string())
