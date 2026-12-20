import pandas as pd,os
W=os.environ['AGENT_WORKSPACE']
for b in ['brooklyn','queens']:
 x=pd.read_csv(f'{W}/{b}_nta_school_population.csv');x=x.dropna(subset=['records_per_10000'])
 print(b,'max rate',x.records_per_10000.max(),'max name',x.loc[x.records_per_10000.idxmax(),'ntaname'],'min positive',x.loc[x.records_per_10000.gt(0),'records_per_10000'].min())
 print('relative groups',x.relative_to_borough.lt(.5).sum(),((x.relative_to_borough>=.5)&(x.relative_to_borough<.8)).sum(),((x.relative_to_borough>=.8)&(x.relative_to_borough<=1.2)).sum(),x.relative_to_borough.gt(1.2).sum())
