import pandas as pd, os
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base):
 df=pd.read_csv(os.path.join(base,f))
 print('\n',f,df.shape)
 print(list(df.columns))
 print('duplicates tracts',df.tractfips.duplicated().sum() if 'tractfips' in df else '')
 if 'casthma_crudeprev' in df:
  x=df.casthma_crudeprev
  print('asthma null',x.isna().sum(),'range',x.min(),x.max(),'unique nulls',df.loc[x.isna(),'countyname'].value_counts().to_dict())
